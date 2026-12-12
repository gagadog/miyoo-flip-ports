// Minimal Miyoo Flip (my355) bring-up: SDL2 KMSDRM + GLES + gamepad.
//
// Usage: ./my355-bringup [frames]
//   frames > 0 : render that many frames then exit (for automated smoke tests)
//   frames = 0 : run until QUIT / Ctrl-C

use sdl2::event::Event;
use sdl2::video::GLProfile;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<String> = std::env::args().collect();
    let max_frames: u64 = args.get(1).and_then(|s| s.parse().ok()).unwrap_or(0);

    let sdl = sdl2::init()?;
    let video = sdl.video()?;

    println!("SDL video driver: {}", video.current_video_driver());
    println!("SDL video drivers: {:?}", video.num_video_displays());

    video.gl_attr().set_context_profile(GLProfile::GLES);
    video.gl_attr().set_context_major_version(3);
    video.gl_attr().set_context_minor_version(0);
    video.gl_attr().set_double_buffer(true);
    video.gl_attr().set_depth_size(24);
    video.gl_attr().set_stencil_size(8);

    let window = video
        .window("OpenPAL3 my355 bring-up", 640, 480)
        .position_centered()
        .fullscreen_desktop()
        .opengl()
        .build()?;

    let gl_context = window.gl_create_context()?;
    window.gl_make_current(&gl_context)?;
    video.gl_set_swap_interval(1)?;

    let gl = unsafe {
        glow::Context::from_loader_function(|s| video.gl_get_proc_address(s) as *const _)
    };

    unsafe {
        use glow::HasContext;
        println!("GL version : {}", gl.get_parameter_string(glow::VERSION));
        println!("GL renderer: {}", gl.get_parameter_string(glow::RENDERER));
        println!("GL vendor  : {}", gl.get_parameter_string(glow::VENDOR));
        gl.clear_color(0.05, 0.08, 0.15, 1.0);
    }

    let controller_subsystem = sdl.game_controller()?;
    controller_subsystem.set_event_state(true);
    let mut controllers = Vec::new();
    for i in 0..controller_subsystem.num_joysticks()? {
        println!(
            "joystick {}: {} (gamecontroller={})",
            i,
            controller_subsystem
                .name_for_index(i)
                .unwrap_or_else(|_| "<unknown>".into()),
            controller_subsystem.is_game_controller(i)
        );
        if controller_subsystem.is_game_controller(i) {
            match controller_subsystem.open(i) {
                Ok(c) => {
                    println!("  opened: {}", c.name());
                    controllers.push(c);
                }
                Err(e) => println!("  open failed: {}", e),
            }
        }
    }
    if controllers.is_empty() {
        println!("no game controller found; keyboard/QUIT still work");
    }

    let mut event_pump = sdl.event_pump()?;
    let mut frame: u64 = 0;
    'running: loop {
        for event in event_pump.poll_iter() {
            match event {
                Event::Quit { .. } => break 'running,
                Event::KeyDown {
                    keycode: Some(k), ..
                } => {
                    println!("key down: {:?}", k);
                    if k == sdl2::keyboard::Keycode::Escape {
                        break 'running;
                    }
                }
                Event::ControllerButtonDown { button, .. } => {
                    println!("controller button down: {:?}", button);
                    if button == sdl2::controller::Button::Start {
                        // Start is the smoke-test exit on a handheld with no keyboard.
                        break 'running;
                    }
                }
                Event::ControllerAxisMotion { axis, value, .. } => {
                    if value.unsigned_abs() > 12000 {
                        println!("controller axis {:?} = {}", axis, value);
                    }
                }
                _ => {}
            }
        }

        unsafe {
            use glow::HasContext;
            gl.clear(glow::COLOR_BUFFER_BIT | glow::DEPTH_BUFFER_BIT);
        }
        window.gl_swap_window();

        frame += 1;
        if max_frames > 0 && frame >= max_frames {
            println!("rendered {} frames, exiting", frame);
            break;
        }
    }

    println!("done at frame {}", frame);
    Ok(())
}
