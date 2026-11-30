// SPDX-License-Identifier: GPL-3.0-or-later

use std::cell::{Cell, RefCell};
use std::rc::Rc;
use std::sync::LazyLock;
use std::time::Duration;

use gst::prelude::DeviceExt;
use gtk::{gio, glib};
use gio::prelude::{DBusProxyExt, ObjectExt};

const SENSOR_BUS: &str = "net.hadess.SensorProxy";
const SENSOR_PATH: &str = "/net/hadess/SensorProxy";
const SETTLE_TIME: Duration = Duration::from_millis(180);
const DBUS_TIMEOUT: i32 = 1800;

pub(crate) fn supported_model() -> bool {
    static SUPPORTED: LazyLock<bool> = LazyLock::new(|| {
        [
            ("/sys/class/dmi/id/sys_vendor", "SAMSUNG ELECTRONICS CO., LTD."),
            ("/sys/class/dmi/id/product_name", "Galaxy Book 12"),
        ]
        .iter()
        .all(|(path, expected)| std::fs::read_to_string(path).is_ok_and(|v| v.trim() == *expected))
    });
    *SUPPORTED
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) enum Lens {
    Front,
    Back,
}

impl Lens {
    pub(crate) fn from_camera(camera: &crate::Camera) -> Option<Self> {
        if !supported_model() {
            return None;
        }
        let props = camera.device().properties()?;
        match (
            props.get::<&str>("device.api").ok()?,
            props.get::<&str>("api.libcamera.path").ok()?,
            props.get::<&str>("api.libcamera.location").ok()?,
        ) {
            ("libcamera", r"\_SB_.PCI0.LNK1", "front") => Some(Self::Front),
            ("libcamera", r"\_SB_.PCI0.LNK0", "back") => Some(Self::Back),
            _ => None,
        }
    }

    pub(crate) fn rotation(self, pose: Pose) -> Rotation {
        use Rotation::{Clockwise, Counterclockwise, Half, None};
        match (self, pose) {
            (_, Pose::Normal) => None,
            (_, Pose::UpsideDown) => Half,
            (Self::Back, Pose::LeftUp) | (Self::Front, Pose::RightUp) => Clockwise,
            (Self::Back, Pose::RightUp) | (Self::Front, Pose::LeftUp) => Counterclockwise,
        }
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) enum Pose {
    Normal,
    LeftUp,
    UpsideDown,
    RightUp,
}

impl Pose {
    fn from_proxy(proxy: &gio::DBusProxy) -> Option<Self> {
        let value = proxy.cached_property("AccelerometerOrientation")?;
        match value.str()? {
            "normal" => Some(Self::Normal),
            "left-up" => Some(Self::LeftUp),
            "bottom-up" => Some(Self::UpsideDown),
            "right-up" => Some(Self::RightUp),
            _ => None,
        }
    }
}

#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub(crate) enum Rotation {
    #[default]
    None,
    Clockwise,
    Half,
    Counterclockwise,
}

impl Rotation {
    pub(crate) fn degrees(self) -> f32 {
        match self {
            Self::None => 0.,
            Self::Clockwise => 90.,
            Self::Half => 180.,
            Self::Counterclockwise => -90.,
        }
    }

    pub(crate) fn swaps_dimensions(self) -> bool {
        matches!(self, Self::Clockwise | Self::Counterclockwise)
    }

    pub(crate) fn video_direction(self) -> gst_video::VideoOrientationMethod {
        use gst_video::VideoOrientationMethod::{_90l, _90r, _180, Identity};
        match self {
            Self::None => Identity,
            Self::Clockwise => _90r,
            Self::Half => _180,
            Self::Counterclockwise => _90l,
        }
    }
}

struct State {
    proxy: RefCell<Option<gio::DBusProxy>>,
    stable: Cell<Option<Pose>>,
    pending: Cell<Option<Pose>>,
    timeout: Cell<Option<glib::SourceId>>,
    changed: Box<dyn Fn(Pose)>,
}

impl State {
    fn observe(self: &Rc<Self>, proxy: &gio::DBusProxy) {
        let candidate = Pose::from_proxy(proxy);
        if candidate == self.pending.get() {
            return;
        }
        self.pending.set(candidate);
        if let Some(source) = self.timeout.take() {
            source.remove();
        }
        let Some(candidate) = candidate else { return };
        if self.stable.get() == Some(candidate) {
            return;
        }
        if self.stable.get().is_none() {
            self.commit(candidate);
            return;
        }

        let weak = Rc::downgrade(self);
        self.timeout.set(Some(glib::timeout_add_local_once(SETTLE_TIME, move || {
            if let Some(state) = weak.upgrade() {
                state.timeout.take();
                state.commit(candidate);
            }
        })));
    }

    fn commit(&self, pose: Pose) {
        self.stable.set(Some(pose));
        (self.changed)(pose);
    }
}

impl Drop for State {
    fn drop(&mut self) {
        if let Some(source) = self.timeout.take() {
            source.remove();
        }
        if let Some(proxy) = self.proxy.take() {
            // Closing this private bus connection also releases the claim if the method fails.
            glib::MainContext::default().spawn_local(release(proxy));
        }
    }
}

pub(crate) struct Tracker(Rc<State>);

impl std::fmt::Debug for Tracker {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        formatter.debug_struct("Tracker").field("pose", &self.pose()).finish()
    }
}

impl Tracker {
    pub(crate) fn start(changed: impl Fn(Pose) + 'static) -> Self {
        let state = Rc::new(State {
            proxy: RefCell::default(),
            stable: Cell::default(),
            pending: Cell::default(),
            timeout: Cell::default(),
            changed: Box::new(changed),
        });
        let weak = Rc::downgrade(&state);
        glib::MainContext::default().spawn_local(async move {
            let proxy = match claim().await {
                Ok(proxy) => proxy,
                Err(error) => {
                    log::warn!("Galaxy Book orientation sensor unavailable: {error}");
                    return;
                }
            };
            let Some(state) = weak.upgrade() else {
                release(proxy).await;
                return;
            };
            let listener = Rc::downgrade(&state);
            proxy.connect_local("g-properties-changed", false, move |values| {
                if let Some(state) = listener.upgrade() {
                    state.observe(&values[0].get::<gio::DBusProxy>().unwrap());
                }
                None
            });
            state.observe(&proxy);
            state.proxy.replace(Some(proxy));
        });
        Self(state)
    }

    pub(crate) fn pose(&self) -> Option<Pose> {
        self.0.stable.get()
    }
}

async fn claim() -> Result<gio::DBusProxy, glib::Error> {
    let address = gio::dbus_address_get_for_bus_sync(gio::BusType::System, gio::Cancellable::NONE)?;
    let flags =
        gio::DBusConnectionFlags::AUTHENTICATION_CLIENT | gio::DBusConnectionFlags::MESSAGE_BUS_CONNECTION;
    let connection = gio::DBusConnection::for_address_future(&address, flags, None).await?;
    let result = async {
        let proxy = gio::DBusProxy::new_future(
            &connection,
            gio::DBusProxyFlags::NONE,
            None,
            Some(SENSOR_BUS),
            SENSOR_PATH,
            SENSOR_BUS,
        )
        .await?;
        proxy
            .call_future("ClaimAccelerometer", None, gio::DBusCallFlags::NONE, DBUS_TIMEOUT)
            .await?;
        Ok(proxy)
    }
    .await;
    if result.is_err() {
        let _ = connection.close_future().await;
    }
    result
}

async fn release(proxy: gio::DBusProxy) {
    let _ = proxy
        .call_future("ReleaseAccelerometer", None, gio::DBusCallFlags::NONE, DBUS_TIMEOUT)
        .await;
    let _ = proxy.connection().close_future().await;
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn measured_four_pose_table() {
        let poses = [Pose::Normal, Pose::LeftUp, Pose::UpsideDown, Pose::RightUp];
        assert_eq!(poses.map(|p| Lens::Back.rotation(p).degrees()), [0., 90., 180., -90.]);
        assert_eq!(poses.map(|p| Lens::Front.rotation(p).degrees()), [0., -90., 180., 90.]);
    }
}
