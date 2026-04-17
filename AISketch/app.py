import re
import anthropic
from flask import Flask, render_template, request, jsonify, Response, stream_with_context

app = Flask(__name__)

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


client = anthropic.Anthropic()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json()
    prompt = data.get("prompt", "").strip()

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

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
