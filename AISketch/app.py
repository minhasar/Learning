import os
import re
import time
import anthropic
from flask import Flask, render_template, request, jsonify, Response, stream_with_context

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Demo sketches — used when ANTHROPIC_API_KEY is not set
# ---------------------------------------------------------------------------
DEMO_SKETCHES = {
    "default": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600">
<defs>
  <filter id="sketch" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency="0.04 0.06" numOctaves="3" seed="2" result="noise"/>
    <feDisplacementMap in="SourceGraphic" in2="noise" scale="3" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="paper">
    <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" stitchTiles="stitch" result="n"/>
    <feColorMatrix type="saturate" values="0" in="n" result="g"/>
    <feBlend in="SourceGraphic" in2="g" mode="multiply"/>
  </filter>
</defs>
<rect width="600" height="600" fill="#faf8f3" filter="url(#paper)"/>
<g filter="url(#sketch)" stroke-linecap="round" stroke-linejoin="round">
  <!-- Sky -->
  <rect x="0" y="0" width="600" height="320" fill="#e8f4f8" opacity="0.4"/>
  <!-- Sun -->
  <path d="M480 80 C490 75,505 78,510 88 C515 98,510 112,500 116 C490 120,476 115,472 105 C468 95,470 85,480 80 Z" stroke="#c8a020" stroke-width="1.8" fill="#fdf0a0" fill-opacity="0.5"/>
  <line x1="510" y1="70" x2="520" y2="60" stroke="#c8a020" stroke-width="1.2"/>
  <line x1="522" y1="88" x2="535" y2="84" stroke="#c8a020" stroke-width="1.2"/>
  <line x1="518" y1="108" x2="530" y2="116" stroke="#c8a020" stroke-width="1.2"/>
  <!-- Clouds -->
  <path d="M80 100 C85 90,100 85,115 90 C118 80,135 76,148 84 C160 76,178 80,180 92 C190 90,200 98,196 108 C192 116,180 118,168 115 C160 122,142 124,130 118 C118 124,100 122,90 114 C80 120,68 112,72 104 C74 98,78 98,80 100 Z" stroke="#8ab0c8" stroke-width="1.2" fill="#d8eaf5" fill-opacity="0.4"/>
  <path d="M300 70 C306 62,320 60,332 66 C336 58,350 56,360 64 C368 58,382 62,382 72 C388 70,396 78,392 86 C388 92,376 94,366 90 C358 96,344 98,334 92 C324 98,308 94,302 86 C296 88,290 80,294 74 C296 68,300 68,300 70 Z" stroke="#8ab0c8" stroke-width="1.2" fill="#d8eaf5" fill-opacity="0.4"/>
  <!-- Ground -->
  <path d="M0 320 C50 310,150 330,200 318 C280 300,350 325,420 315 C480 305,550 320,600 312 L600 600 L0 600 Z" stroke="#5a7840" stroke-width="1.5" fill="#c8d8a0" fill-opacity="0.35"/>
  <!-- Hill -->
  <path d="M100 320 C150 260,250 240,320 260 C380 275,420 310,460 320" stroke="#4a6830" stroke-width="1.8" fill="none"/>
  <!-- Tree trunk -->
  <path d="M295 420 C292 390,290 360,293 330 C296 300,300 275,298 260" stroke="#3d2810" stroke-width="3" fill="none"/>
  <path d="M298 380 C310 370,325 355,330 340" stroke="#3d2810" stroke-width="1.8" fill="none"/>
  <path d="M295 350 C280 338,268 322,265 308" stroke="#3d2810" stroke-width="1.8" fill="none"/>
  <!-- Tree canopy -->
  <path d="M240 270 C248 240,268 220,295 215 C322 210,348 225,360 250 C372 268,368 295,355 310 C340 325,318 330,298 328 C275 330,252 320,242 304 C232 290,233 278,240 270 Z" stroke="#2a5020" stroke-width="2" fill="#a8c878" fill-opacity="0.3"/>
  <path d="M255 258 C264 235,282 222,300 220 C316 218,336 228,346 245" stroke="#3a6828" stroke-width="1.2" fill="none"/>
  <!-- Canopy hatching -->
  <line x1="258" y1="275" x2="272" y2="260" stroke="#3a5820" stroke-width="0.7" opacity="0.45"/>
  <line x1="268" y1="282" x2="282" y2="267" stroke="#3a5820" stroke-width="0.7" opacity="0.45"/>
  <line x1="278" y1="288" x2="292" y2="273" stroke="#3a5820" stroke-width="0.7" opacity="0.45"/>
  <line x1="310" y1="282" x2="324" y2="267" stroke="#3a5820" stroke-width="0.7" opacity="0.45"/>
  <line x1="322" y1="275" x2="336" y2="260" stroke="#3a5820" stroke-width="0.7" opacity="0.45"/>
  <!-- Grass strokes -->
  <path d="M140 320 C142 310,144 305,143 298" stroke="#4a7030" stroke-width="1" fill="none"/>
  <path d="M155 318 C157 308,160 302,158 295" stroke="#4a7030" stroke-width="1" fill="none"/>
  <path d="M400 316 C402 306,405 300,403 293" stroke="#4a7030" stroke-width="1" fill="none"/>
  <path d="M415 318 C417 308,420 302,418 295" stroke="#4a7030" stroke-width="1" fill="none"/>
  <!-- Fence -->
  <line x1="60" y1="360" x2="60" y2="400" stroke="#8a6840" stroke-width="1.5"/>
  <line x1="90" y1="358" x2="90" y2="398" stroke="#8a6840" stroke-width="1.5"/>
  <line x1="120" y1="360" x2="120" y2="400" stroke="#8a6840" stroke-width="1.5"/>
  <line x1="150" y1="362" x2="150" y2="402" stroke="#8a6840" stroke-width="1.5"/>
  <path d="M58 370 C75 368,95 370,122 369 C138 368,152 370,155 370" stroke="#8a6840" stroke-width="1.2" fill="none"/>
  <path d="M58 385 C75 383,95 385,122 384 C138 383,152 385,155 385" stroke="#8a6840" stroke-width="1.2" fill="none"/>
  <!-- Bird silhouettes -->
  <path d="M200 130 C204 126,210 126,214 130" stroke="#3a3020" stroke-width="1.2" fill="none"/>
  <path d="M220 118 C225 113,232 113,237 118" stroke="#3a3020" stroke-width="1.2" fill="none"/>
  <path d="M160 145 C164 141,169 141,173 145" stroke="#3a3020" stroke-width="1.2" fill="none"/>
  <!-- Ground shadow under tree -->
  <path d="M260 424 C275 430,310 432,340 426" stroke="#3a3820" stroke-width="0.8" fill="none" opacity="0.4"/>
  <path d="M265 428 C280 434,315 436,338 430" stroke="#3a3820" stroke-width="0.6" fill="none" opacity="0.3"/>
</g>
</svg>""",

    "cat": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600">
<defs>
  <filter id="sketch" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency="0.04 0.06" numOctaves="3" seed="5" result="noise"/>
    <feDisplacementMap in="SourceGraphic" in2="noise" scale="3" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="paper">
    <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" stitchTiles="stitch" result="n"/>
    <feColorMatrix type="saturate" values="0" in="n" result="g"/>
    <feBlend in="SourceGraphic" in2="g" mode="multiply"/>
  </filter>
</defs>
<rect width="600" height="600" fill="#faf8f3" filter="url(#paper)"/>
<g filter="url(#sketch)" stroke-linecap="round" stroke-linejoin="round">
  <!-- Window frame -->
  <path d="M150 80 C148 78,148 76,152 74 L448 74 C452 74,452 78,450 80 L450 480 C450 484,446 485,444 484 L156 484 C152 484,150 482,150 480 Z" stroke="#5a4830" stroke-width="2.5" fill="#d8c8a8" fill-opacity="0.2"/>
  <line x1="300" y1="74" x2="300" y2="484" stroke="#5a4830" stroke-width="1.8"/>
  <line x1="150" y1="280" x2="450" y2="280" stroke="#5a4830" stroke-width="1.8"/>
  <!-- Rain on window -->
  <line x1="200" y1="90" x2="195" y2="130" stroke="#7090b0" stroke-width="0.8" opacity="0.6"/>
  <line x1="230" y1="85" x2="225" y2="128" stroke="#7090b0" stroke-width="0.8" opacity="0.6"/>
  <line x1="260" y1="90" x2="255" y2="132" stroke="#7090b0" stroke-width="0.8" opacity="0.6"/>
  <line x1="185" y1="140" x2="180" y2="180" stroke="#7090b0" stroke-width="0.8" opacity="0.5"/>
  <line x1="215" y1="135" x2="210" y2="178" stroke="#7090b0" stroke-width="0.8" opacity="0.5"/>
  <line x1="245" y1="140" x2="240" y2="182" stroke="#7090b0" stroke-width="0.8" opacity="0.5"/>
  <line x1="320" y1="88" x2="315" y2="128" stroke="#7090b0" stroke-width="0.8" opacity="0.6"/>
  <line x1="350" y1="92" x2="345" y2="135" stroke="#7090b0" stroke-width="0.8" opacity="0.6"/>
  <line x1="380" y1="86" x2="375" y2="130" stroke="#7090b0" stroke-width="0.8" opacity="0.6"/>
  <line x1="410" y1="94" x2="405" y2="136" stroke="#7090b0" stroke-width="0.8" opacity="0.5"/>
  <!-- Windowsill -->
  <path d="M130 484 C140 482,200 486,300 484 C400 482,460 486,470 484 L470 510 C460 512,350 508,300 510 C250 512,140 508,130 510 Z" stroke="#5a4830" stroke-width="2" fill="#c8a870" fill-opacity="0.3"/>
  <!-- Cat body -->
  <path d="M220 520 C218 490,215 460,218 430 C220 405,225 390,230 375 C235 355,238 340,235 320 C232 305,225 295,228 280 C230 268,238 260,250 255 C262 250,278 252,290 258 C302 264,310 275,312 290 C314 305,308 318,305 335 C300 355,298 370,300 390 C302 408,308 425,310 450 C312 470,310 495,308 520" stroke="#3a3020" stroke-width="2.2" fill="#e8d8b8" fill-opacity="0.35"/>
  <!-- Cat head -->
  <path d="M240 255 C242 230,252 210,268 205 C282 200,298 205,308 218 C318 230,320 248,315 260 C310 272,298 278,284 280 C268 282,252 275,244 264 C238 256,240 255,240 255 Z" stroke="#3a3020" stroke-width="2.2" fill="#e8d8b8" fill-opacity="0.4"/>
  <!-- Ears -->
  <path d="M248 220 C245 205,240 192,242 185 C245 178,255 182,260 190 C264 198,262 212,258 220 Z" stroke="#3a3020" stroke-width="1.8" fill="#e8c0a8" fill-opacity="0.4"/>
  <path d="M302 218 C304 202,310 190,315 184 C318 178,326 182,326 190 C326 198,320 210,314 218 Z" stroke="#3a3020" stroke-width="1.8" fill="#e8c0a8" fill-opacity="0.4"/>
  <!-- Eyes -->
  <path d="M262 238 C264 233,270 231,275 234 C278 237,278 243,275 245 C270 248,264 246,262 242 Z" stroke="#2a2018" stroke-width="1.5" fill="#e8c840" fill-opacity="0.7"/>
  <path d="M295 237 C297 232,303 230,308 233 C311 236,311 242,308 244 C303 247,297 245,295 241 Z" stroke="#2a2018" stroke-width="1.5" fill="#e8c840" fill-opacity="0.7"/>
  <circle cx="270" cy="240" r="2.5" fill="#1a1008"/>
  <circle cx="302" cy="239" r="2.5" fill="#1a1008"/>
  <!-- Nose -->
  <path d="M282 255 C284 252,288 252,290 255 C288 258,284 258,282 255 Z" stroke="#c06080" stroke-width="1" fill="#d07090" fill-opacity="0.6"/>
  <!-- Whiskers -->
  <line x1="250" y1="258" x2="210" y2="252" stroke="#3a3020" stroke-width="0.8" opacity="0.7"/>
  <line x1="250" y1="262" x2="208" y2="262" stroke="#3a3020" stroke-width="0.8" opacity="0.7"/>
  <line x1="318" y1="258" x2="358" y2="252" stroke="#3a3020" stroke-width="0.8" opacity="0.7"/>
  <line x1="318" y1="262" x2="360" y2="262" stroke="#3a3020" stroke-width="0.8" opacity="0.7"/>
  <!-- Tail -->
  <path d="M308 500 C330 480,355 460,365 435 C372 415,368 395,355 385 C342 375,330 380,325 392" stroke="#3a3020" stroke-width="2.2" fill="none"/>
  <!-- Fur stripes -->
  <path d="M245 310 C255 308,268 310,278 308" stroke="#8a7050" stroke-width="0.8" opacity="0.5"/>
  <path d="M242 325 C252 323,268 325,280 323" stroke="#8a7050" stroke-width="0.8" opacity="0.5"/>
  <path d="M244 340 C254 338,268 340,280 338" stroke="#8a7050" stroke-width="0.8" opacity="0.5"/>
</g>
</svg>""",

    "coffee": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600">
<defs>
  <filter id="sketch" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency="0.04 0.06" numOctaves="3" seed="8" result="noise"/>
    <feDisplacementMap in="SourceGraphic" in2="noise" scale="3" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="paper">
    <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" stitchTiles="stitch" result="n"/>
    <feColorMatrix type="saturate" values="0" in="n" result="g"/>
    <feBlend in="SourceGraphic" in2="g" mode="multiply"/>
  </filter>
</defs>
<rect width="600" height="600" fill="#faf8f3" filter="url(#paper)"/>
<g filter="url(#sketch)" stroke-linecap="round" stroke-linejoin="round">
  <!-- Table surface -->
  <path d="M50 420 C100 415,200 422,300 418 C400 414,500 420,550 416 L560 445 C500 450,400 444,300 448 C200 452,100 445,40 450 Z" stroke="#5a4020" stroke-width="2" fill="#c8a060" fill-opacity="0.25"/>
  <!-- Table edge -->
  <path d="M40 450 C100 445,200 452,300 448 C400 444,500 450,560 445 L560 460 L40 465 Z" stroke="#4a3010" stroke-width="1.5" fill="#a07840" fill-opacity="0.3"/>
  <!-- Saucer -->
  <path d="M195 420 C210 412,250 408,300 410 C350 408,390 412,405 420 C415 428,410 436,400 438 C375 444,340 446,300 445 C260 446,225 444,200 438 C188 434,185 428,195 420 Z" stroke="#3a2810" stroke-width="1.8" fill="#e8d8b8" fill-opacity="0.4"/>
  <!-- Saucer hatching -->
  <line x1="210" y1="435" x2="220" y2="425" stroke="#4a3818" stroke-width="0.7" opacity="0.4"/>
  <line x1="225" y1="438" x2="238" y2="426" stroke="#4a3818" stroke-width="0.7" opacity="0.4"/>
  <line x1="365" y1="436" x2="378" y2="425" stroke="#4a3818" stroke-width="0.7" opacity="0.4"/>
  <line x1="378" y1="432" x2="390" y2="422" stroke="#4a3818" stroke-width="0.7" opacity="0.4"/>
  <!-- Cup body -->
  <path d="M225 300 C222 310,218 340,220 370 C222 395,228 415,238 420 C258 428,282 430,300 430 C318 430,342 428,362 420 C372 415,378 395,380 370 C382 340,378 310,375 300 Z" stroke="#3a2810" stroke-width="2.2" fill="#e8d0a0" fill-opacity="0.35"/>
  <!-- Cup rim -->
  <path d="M220 300 C240 290,270 286,300 286 C330 286,360 290,380 300 C388 306,386 314,378 318 C358 326,330 328,300 328 C270 328,242 326,222 318 C214 314,212 306,220 300 Z" stroke="#3a2810" stroke-width="2" fill="#e8d8b8" fill-opacity="0.4"/>
  <!-- Coffee surface -->
  <path d="M232 305 C250 298,275 295,300 295 C325 295,350 298,368 305 C375 309,373 315,366 318 C348 324,325 326,300 326 C275 326,252 324,234 318 C226 315,225 309,232 305 Z" stroke="#6a3808" stroke-width="1.2" fill="#8a5020" fill-opacity="0.6"/>
  <!-- Latte art swirl -->
  <path d="M290 308 C295 304,305 304,310 308 C314 312,312 318,306 320 C300 322,294 320,290 316 C287 312,288 308,292 308" stroke="#e8c870" stroke-width="1" fill="none" opacity="0.8"/>
  <path d="M278 312 C284 306,298 302,312 306 C320 310,322 318,316 322" stroke="#e8c870" stroke-width="0.8" fill="none" opacity="0.6"/>
  <!-- Handle -->
  <path d="M378 330 C395 325,415 330,420 345 C425 360,418 378,405 385 C392 390,378 385,376 375" stroke="#3a2810" stroke-width="2" fill="none"/>
  <!-- Steam -->
  <path d="M270 280 C268 268,272 256,270 244 C268 232,264 222,266 212" stroke="#b0b8c0" stroke-width="1.2" fill="none" opacity="0.6"/>
  <path d="M300 278 C302 264,298 250,302 238 C305 226,302 214,304 202" stroke="#b0b8c0" stroke-width="1.2" fill="none" opacity="0.6"/>
  <path d="M330 280 C332 266,328 252,332 240 C335 228,334 216,336 206" stroke="#b0b8c0" stroke-width="1.2" fill="none" opacity="0.6"/>
  <!-- Cup shading -->
  <line x1="230" y1="345" x2="235" y2="370" stroke="#4a3010" stroke-width="0.8" opacity="0.35"/>
  <line x1="238" y1="342" x2="243" y2="368" stroke="#4a3010" stroke-width="0.8" opacity="0.35"/>
  <line x1="360" y1="345" x2="365" y2="370" stroke="#4a3010" stroke-width="0.8" opacity="0.35"/>
  <line x1="368" y1="342" x2="372" y2="367" stroke="#4a3010" stroke-width="0.8" opacity="0.35"/>
  <!-- Spoon -->
  <path d="M340 432 C355 428,375 420,390 408 C398 402,400 394,395 390 C390 386,382 388,376 395 C368 404,356 416,340 424" stroke="#8a8878" stroke-width="1.5" fill="none"/>
  <path d="M392 390 C395 386,400 384,404 386 C408 388,408 394,405 398 C400 402,394 400,392 396" stroke="#8a8878" stroke-width="1.2" fill="#c8c8b8" fill-opacity="0.4"/>
  <!-- Table wood grain -->
  <path d="M80 430 C150 428,250 432,350 429 C430 427,510 431,530 429" stroke="#8a6030" stroke-width="0.6" opacity="0.3" fill="none"/>
  <path d="M60 438 C140 436,240 440,340 437 C420 435,510 439,545 437" stroke="#8a6030" stroke-width="0.6" opacity="0.25" fill="none"/>
</g>
</svg>""",
}

DEMO_KEYWORDS = {
    "cat": "cat",
    "kitten": "cat",
    "coffee": "coffee",
    "cup": "coffee",
    "mug": "coffee",
    "cafe": "coffee",
    "tree": "default",
    "forest": "default",
    "nature": "default",
}


def get_demo_svg(prompt):
    p = prompt.lower()
    for keyword, key in DEMO_KEYWORDS.items():
        if keyword in p:
            return DEMO_SKETCHES[key]
    return DEMO_SKETCHES["default"]

SYSTEM_PROMPT = """You are an expert SVG artist specializing in hand-drawn sketch-style illustrations.

When asked to draw something, output ONLY the raw SVG code — no markdown, no explanation, no code fences.

=== MANDATORY SVG STRUCTURE ===

Always start with exactly:
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600">

Always include this defs block immediately after the opening tag:
<defs>
  <filter id="sketch" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency="0.04 0.06" numOctaves="3" seed="2" result="noise"/>
    <feDisplacementMap in="SourceGraphic" in2="noise" scale="3" xChannelSelector="R" yChannelSelector="G" result="displaced"/>
    <feComposite in="displaced" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="paper" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" stitchTiles="stitch" result="paperNoise"/>
    <feColorMatrix type="saturate" values="0" in="paperNoise" result="grayNoise"/>
    <feBlend in="SourceGraphic" in2="grayNoise" mode="multiply"/>
  </filter>
</defs>

=== DRAWING STYLE RULES ===

1. BACKGROUND: Start with a light cream paper background:
   <rect width="600" height="600" fill="#faf8f3" filter="url(#paper)"/>

2. MAIN CONTENT: Wrap all drawing elements in:
   <g filter="url(#sketch)" stroke-linecap="round" stroke-linejoin="round">
   ... your drawing here ...
   </g>

3. LINE STYLE:
   - Main outlines: stroke="#1a1108" stroke-width="2" fill="none"
   - Details: stroke="#2d2010" stroke-width="1.2" fill="none"
   - Light details: stroke="#3d3020" stroke-width="0.8" fill="none"
   - Never use pure black (#000000) — use warm dark tones

4. ORGANIC PATHS: Make all lines slightly wobbly using cubic bezier curves.
   Instead of straight lines like L 100 200, use curves like C 95 195, 105 205, 100 200
   Every line should have gentle S-curves and slight imperfections.

5. SHADING TECHNIQUES (use generously):
   - Hatching: groups of parallel diagonal lines spaced ~4-6px apart
     Example: <line x1="x" y1="y" x2="x2" y2="y2" stroke="#4a3820" stroke-width="0.7" opacity="0.5"/>
   - Cross-hatching: add perpendicular hatching over hatching for darker areas
   - Stippling: dots for texture (<circle cx="x" cy="y" r="0.8" fill="#3d3020" opacity="0.4"/>)
   - Scribble fills: quick loose curved lines inside shapes

6. SKETCH MARKS:
   - Add small emphasis marks at corners and tips (tiny curved lines)
   - Include subtle construction lines barely visible (opacity="0.15")
   - Double lines on main outlines for weight (slightly offset second stroke)
   - Vary stroke-width between 1.5 and 3 for the same object

7. DETAIL DENSITY:
   - Draw at least 8-15 distinct SVG elements per sketch
   - Include foreground, midground, and background elements where applicable
   - Add texture marks (hatching/stippling) to at least 40% of solid areas
   - Include cast shadows as hatching offset from objects

8. FILLS: Only use very light, semi-transparent fills:
   - Light fill areas: fill="#e8ddc8" opacity="0.3" (not fill="none")
   - Darker fill suggestion: fill="#c8b898" opacity="0.25"
   - Never use solid dark fills — suggest volume through hatching instead

=== EXAMPLE PATH STYLE ===

For a circle, instead of <circle>, use a wobbly path:
<path d="M 300 200 C 340 195, 360 230, 355 260 C 350 300, 315 325, 280 320 C 240 315, 215 285, 220 250 C 225 210, 260 205, 300 200 Z" stroke="#1a1108" stroke-width="2" fill="none"/>

=== COMPOSITION ===

- Fill most of the 600x600 canvas meaningfully
- Center the main subject around coordinates 300, 300
- Add contextual elements (ground, sky, environment) when appropriate
- Make sketches look like quick but skilled artist studies

Remember: Output ONLY the SVG code, starting with <svg and ending with </svg>"""


DEMO_MODE = not os.environ.get("ANTHROPIC_API_KEY")
client = anthropic.Anthropic() if not DEMO_MODE else None


@app.route("/")
def index():
    return render_template("index.html", demo_mode=DEMO_MODE)


@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json()
    prompt = data.get("prompt", "").strip()

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

    if DEMO_MODE:
        svg = get_demo_svg(prompt)

        def stream_demo():
            # Stream the SVG char-by-char in small chunks to simulate real generation
            chunk_size = 12
            for i in range(0, len(svg), chunk_size):
                yield f"data: {svg[i:i+chunk_size]}\n\n"
                time.sleep(0.01)
            yield "data: [DONE] 0 0 0 0\n\n"

        return Response(
            stream_with_context(stream_demo()),
            mimetype="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    def stream_svg():
        try:
            with client.messages.stream(
                model="claude-opus-4-7",
                max_tokens=8000,
                system=[
                    {
                        "type": "text",
                        "text": SYSTEM_PROMPT,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                messages=[
                    {
                        "role": "user",
                        "content": f"Draw a detailed hand-drawn sketch of: {prompt}\n\nRemember: output ONLY the SVG code.",
                    }
                ],
            ) as stream:
                for text in stream.text_stream:
                    yield f"data: {text}\n\n"

                final = stream.get_final_message()
                usage = final.usage
                yield f"data: [DONE] {usage.input_tokens} {usage.output_tokens} {usage.cache_read_input_tokens or 0} {usage.cache_creation_input_tokens or 0}\n\n"

        except anthropic.APIError as e:
            yield f"data: [ERROR] {str(e)}\n\n"

    return Response(
        stream_with_context(stream_svg()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
