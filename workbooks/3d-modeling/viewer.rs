// bboxy450-workbooks. Keep credit with the renderer.
// https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
// Adapted from bboxy450 Singularity's CAD kit (guest entry and input).
// https://github.com/bboxy450/bboxy450-singularity/tree/main/crates/bboxy450-servitor-kit
#![no_std]
use bboxy450_servitor::*;

bboxy450_servitor::meta!(
    r#"{"title":"Solid view","w":768,"h":512,"ports":[],"job":"Inspect the triangles of one local STL","watch":"Drag to orbit. Use + and - for zoom, R to reset.","dismiss":"Close the view."}"#
);

const MESH: &[u8] = include_bytes!("model.stl");
const W: usize = 576;
const H: usize = 300;
const N: usize = W * H;
type V = [f32; 3];
#[repr(C)]
#[derive(Clone, Copy)]
struct View {
    yaw: f32,
    pitch: f32,
    zoom: f32,
    last: [f32; 2],
    dragging: u32,
}
const HOME: View = View {
    yaw: -0.38,
    pitch: 0.85,
    zoom: 1.,
    last: [0.; 2],
    dragging: 0,
};
static mut VIEW: View = HOME;
bboxy450_servitor::state!(VIEW);
static mut DEPTH: [f32; N] = [0.; N];
static mut COLOR: [u32; N] = [0; N];

fn trig(a: f32) -> (f32, f32) {
    let mut x = a % 6.2831855;
    if x > 3.1415927 {
        x -= 6.2831855
    }
    if x < -3.1415927 {
        x += 6.2831855
    }
    let mut c = 1.;
    if x > 1.5707964 {
        x = 3.1415927 - x;
        c = -1.;
    }
    if x < -1.5707964 {
        x = -3.1415927 - x;
        c = -1.;
    }
    let t = x * x;
    (
        x * (1. - t * (1. / 6. - t * (1. / 120. - t * (1. / 5040. - t / 362880.)))),
        c * (1. - t * (0.5 - t * (1. / 24. - t * (1. / 720. - t / 40320.)))),
    )
}
fn triangle([a, b, c]: [V; 3], depth: &mut [f32], colors: &mut [u32]) {
    let [dx, dy, dz] = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
    let [ex, ey, ez] = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    let area = dx * ey - dy * ex;
    if area.abs() < 0.001 {
        return;
    }
    let nx = dy * ez - dz * ey;
    let ny = dz * ex - dx * ez;
    let light =
        ((0.35 * nx + 0.55 * ny - 0.76 * area).abs() / (nx.abs() + ny.abs() + area.abs())).min(1.);
    let k = (light * 155.) as u32;
    let color = ((34 + k) << 16) | ((106 + k) << 8) | (132 + k.min(123));
    let low = |i: usize| a[i].min(b[i]).min(c[i]).max(0.) as usize;
    let high = |i: usize| a[i].max(b[i]).max(c[i]).max(0.) as usize + 1;
    for y in low(1)..high(1).min(H) {
        let py = y as f32 + 0.5 - a[1];
        for x in low(0)..high(0).min(W) {
            let px = x as f32 + 0.5 - a[0];
            let u = (px * ey - py * ex) / area;
            let v = (py * dx - px * dy) / area;
            if u < -0.00001 || v < -0.00001 || u + v > 1.00001 {
                continue;
            }
            let i = y * W + x;
            let z = a[2] + u * dz + v * ez;
            if z > depth[i] {
                depth[i] = z;
                colors[i] = color;
            }
        }
    }
}
#[unsafe(no_mangle)]
pub extern "C" fn frame(dt: f32) {
    let view = unsafe { &mut *core::ptr::addr_of_mut!(VIEW) };
    let m = input();
    let step = dt.min(0.08) * 1.7;
    if m.down != 0 && view.dragging != 0 {
        view.yaw += (m.x - view.last[0]) * 0.009;
        view.pitch += (m.y - view.last[1]) * 0.009;
    }
    view.last = [m.x, m.y];
    view.dragging = m.down;
    if key(key::LEFT) {
        view.yaw -= step
    }
    if key(key::RIGHT) {
        view.yaw += step
    }
    if key(key::UP) {
        view.pitch += step
    }
    if key(key::DOWN) {
        view.pitch -= step
    }
    if key('+' as u32) || key('=' as u32) {
        view.zoom += step
    }
    if key('-' as u32) {
        view.zoom -= step
    }
    if m.tap != 0 && m.y > 452. {
        if m.x > 680. {
            view.zoom += 0.2
        } else if m.x > 610. {
            view.zoom -= 0.2
        } else if m.x > 500. {
            *view = HOME
        }
    }
    if key('r' as u32) {
        *view = HOME
    }
    view.zoom = view.zoom.clamp(0.3, 3.);
    let (sy, cy) = trig(view.yaw);
    let (sp, cp) = trig(view.pitch);
    let d = unsafe { &mut *core::ptr::addr_of_mut!(DEPTH) };
    let colors = unsafe { &mut *core::ptr::addr_of_mut!(COLOR) };
    d.fill(f32::NEG_INFINITY);
    colors.fill(0);
    let scale = SCALE * view.zoom;
    for face in MESH[84..].chunks_exact(50) {
        let mut p = [[0.; 3]; 3];
        for (i, v) in p.iter_mut().enumerate() {
            let get = |j: usize| {
                let o = 12 + i * 12 + j * 4;
                (f32::from_le_bytes([face[o], face[o + 1], face[o + 2], face[o + 3]]) - CENTER[j])
                    * scale
            };
            let (x, y, z) = (get(0), get(1), get(2));
            let t = x * sy + y * cy;
            *v = [
                288. + x * cy - y * sy,
                150. - t * sp - z * cp,
                z * sp - t * cp,
            ];
        }
        triangle(p, d, colors);
    }
    sky(0x101e2b);
    rect(0., 0., 768., 512., 0x101e2b, 1.);
    for k in 0..24 {
        rect(k as f32 * 32., 64., 1., 380., 0x1a3040, 1.);
    }
    for k in 0..13 {
        rect(0., 64. + k as f32 * 32., 768., 1., 0x1a3040, 1.);
    }
    for (y, row) in colors.chunks_exact(W).enumerate() {
        let mut x = 0;
        while x < W {
            let from = x;
            let color = row[x];
            x += 1;
            while x < W && row[x] == color {
                x += 1
            }
            if color != 0 {
                rect(
                    from as f32 * 4. / 3.,
                    54. + y as f32 * 4. / 3.,
                    (x - from) as f32 * 4. / 3. + 0.1,
                    1.42,
                    color,
                    1.,
                )
            }
        }
    }
    text(22., 18., "SOLID VIEW", 3., 0xdff7ff);
    text(270., 21., LABEL, 2., 0x84d5ed);
    text(22., 474., "DRAG TO ORBIT", 2., 0x9cb7cb);
    for (x, w, label) in [(506., 94., "RESET"), (612., 60., " - "), (684., 60., " + ")] {
        rect(x, 460., w, 40., 0x224257, 1.);
        text(x + 14., 473., label, 2., 0xdff7ff);
    }
}
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}
