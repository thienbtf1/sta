import subprocess, sys, os, json
STYLE = ("Clean flat 2D anime style exactly like image 3 (same setting, same colors, same line art): crisp thin line art, flat cel colors, soft simple shading, bright clear blue sky. "
         "Keep the characters' faces recognizable from image 1 (Elon Musk character: short dark-brown hair, black t-shirt with white X logo, sunglasses) and image 2 (Jeff Bezos character: completely bald shiny head, brown cowboy hat, navy shirt, dark pants). "
         "Setting is the same sunny seaside rocket launch site with the tall steel launch tower with two mechanical catching arms and the white café table, unless stated otherwise. 16:9, no text, no captions. Scene: ")
# id, gen_seconds, keyframe prompt, motion prompt
SHOTS = [
 ("01", 3, None, "Musk calmly slides the golden globe trophy across the table toward himself with one hand, both men keep polite fake smiles. Static wide camera."),
 ("02", 2, "Close-up insert shot on the white café table: Musk's hand pulling the golden globe trophy, and Bezos's single index finger pressed on the trophy base stopping it. Coffee cups at the edges.", "The trophy stops abruptly under Bezos's single finger, slight tension, the trophy wobbles. Static close-up."),
 ("03", 2, "Close-up of Bezos's face (bald, cowboy hat) at the café table, one eyebrow raised high, a calm confident smirk, launch tower blurred behind.", "Bezos slowly raises one eyebrow higher and his smirk widens. Subtle slow push-in."),
 ("04", 2, "Close-up of Musk's face at the café table, his index finger pulling his sunglasses down his nose, eyes narrowed and sharp, sea blurred behind.", "Musk slowly pulls his sunglasses down, eyes narrow into a glare. Subtle slow push-in."),
 ("05", 3, "Medium shot: Bezos standing beside the café table tossing a shiny solid steel ball up in one hand with a mischievous grin, Musk in the background still seated.", "Bezos tosses the steel ball up once, catches it, then winds up and throws it hard toward the camera-left. Camera follows the throw."),
 ("06", 3, "Close-up: Musk holding up a large flat panel of thick dark armored truck window glass like a shield in front of his face, a steel ball hitting it in the center.", "The steel ball hits the glass and the glass cracks into a big spiderweb pattern; behind the cracked glass Musk's face freezes deadpan, blinking once. Static camera, comedic beat."),
 ("07", 3, "Dramatic low-angle shot: Musk standing tall, angry, red glow in his eyes, the huge steel launch tower behind him with its two giant mechanical catching arms beginning to swing.", "The two giant mechanical arms of the launch tower swing down toward the camera with heavy mechanical motion, dust blowing, Musk points forward. Slow dramatic tilt up."),
 ("08", 3, "Wide shot: the two giant mechanical catching arms of the launch tower clamping Bezos around the waist and lifting him high into the air like catching a rocket, Bezos's legs dangling, cowboy hat still on.", "The mechanical arms lift Bezos higher into the air; he dangles and kicks his legs. Camera slowly pulls back."),
 ("09", 2, "Close-up: Bezos clamped between the mechanical arms throwing his bald head back, mouth wide open in a huge booming laugh, visible circular sound-wave rings radiating from him.", "Bezos laughs hugely, expanding circular shockwave rings blast outward and the mechanical arms crack and shatter into steel pieces. Camera shake."),
 ("10", 3, "Medium shot: Bezos landing on the ground in a crouch, then pulling back his arm holding a glowing orange curved smile-shaped arrow (like the Amazon logo arrow) ready to throw like a boomerang.", "Bezos rises from the crouch and hurls the glowing orange smile-arrow like a boomerang; it spins away fast leaving an orange light trail. Camera follows."),
 ("11", 2, "Wide shot: a glowing orange spinning smile-arrow boomerang curving through the air, Musk ducking low under it, the launch tower behind.", "The boomerang whooshes over ducking Musk and slices clean through the top of the launch tower; sparks fly and the top section slowly slides off. Camera pans with the boomerang."),
 ("12", 3, "Low angle looking up: Musk snapping his fingers raised to the sky; high above, thousands of small glowing white satellites forming lines like a constellation net.", "Musk snaps; the thousands of glowing satellites streak down from the sky like a meteor shower forming a net falling toward the ground. Camera tilts up then down."),
 ("13", 3, "Medium shot: Bezos holding his palm out; in front of him a glowing orange box-shaped portal opens in the air and hundreds of brown cardboard delivery boxes with smile-arrow logos pour out stacking into a tall fortress wall.", "Boxes keep pouring from the portal and stack up instantly into a fortress; glowing falling satellites bounce off the cardboard wall with sparks. Camera pulls back."),
 ("14", 3, "Top-down aerial shot: a big fortress made of brown cardboard boxes on the launch site concrete, a rain of glowing satellite streaks crashing onto it from above, sparks everywhere, tiny Musk on one side.", "Satellites keep raining down and bouncing off the box fortress in bursts of sparks. Slow rotating top-down camera."),
 ("15", 2, "Close-up of the ground at the foot of the cardboard box fortress: the concrete cracks and bulges as a huge spinning tunnel boring drill head starts breaking through from below.", "The giant drill head bursts up through the concrete with rubble flying, the box fortress above it collapses. Camera shake."),
 ("16", 2, "Medium shot: Bezos flying upward out of collapsing cardboard boxes, standing on a giant white feather like a surfboard, cowboy hat on, cheerful fierce grin.", "Bezos surfs the giant feather upward into the blue sky, boxes falling away beneath him. Camera follows upward."),
 ("17", 3, "In the bright blue sky above the launch site: Musk riding astride a flying stainless steel rocket booster with flames from its engines, chasing Bezos who surfs a giant white feather.", "Musk on the rocket booster and Bezos on the feather spiral around each other at high speed through the clouds. Dynamic tracking camera."),
 ("18", 2, "Mid-air close shot in the sky: Musk firing a flamethrower with a big orange flame, Bezos swinging a giant white feather like a sword, the flame and feather clashing in the center.", "Flame and feather clash repeatedly, sparks and embers burst, both push against each other. Fast dynamic camera with impact frames."),
]
if __name__ == "__main__":
    mode = sys.argv[1]
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    for sid, dur, kp, mp in SHOTS:
        if only and sid not in only: continue
        if mode == "frames":
            if sid == "01" or (os.path.exists(f"k{sid}.png") and not only): continue
            r = subprocess.run(["python3", "-I", "../img.py", f"k{sid}.png", STYLE + kp, "musk.png", "bezos.png", "k01.png"], capture_output=True, text=True)
            print(sid, (r.stdout + r.stderr).strip().splitlines()[-1], flush=True)
        else:
            if os.path.exists(f"c{sid}.mp4") and not only: continue
            prompt = "Clean flat 2D anime style, same art style and same characters as the first frame, smooth anime animation, no on-screen text. " + mp
            env = dict(os.environ, VMODEL="x-ai/grok-imagine-video", VAUDIO="0")
            r = subprocess.run(["python3", "-I", "../vid.py", f"c{sid}.mp4", str(dur), prompt, f"k{sid}.png"], capture_output=True, text=True, env=env)
            print(sid, (r.stdout + r.stderr).strip().splitlines()[-1], flush=True)
