# Multimodal Scene Designer - PoC

A web-based toolkit that connects **narrative structure**, **scene geometry**, and **image generation prompts** via a shared JSON/AST representation.

## Features

- 📖 **Narrative → Geometry**: Define story events and derive scene compositions automatically
- 🎨 **Geometry Canvas**: Visually arrange characters and camera positions
- 🎬 **Multi-scene Presets**: Swap between multiple demo scenes and keep the canvas, narrative, and prompt in sync
- 🤖 **Auto Prompt Generation**: Generate detailed image prompts from scene geometry
- 💾 **Single JSON Format**: Store everything (characters, world, scenes, geometry, prompts) in one file

## Quick Start

Open index.html in a modern browser. Keep editor.css and all JavaScript files beside it. There is no build step or server.

Drag the numbered actors, camera C and target + on the floor plan. The camera view, framing warnings and English prompt update as you move them. Use 複製 for an alternate shot, JSONを保存 to keep a project across reloads, and JSONを開く to resume. PNG保存 exports a clean frame without the composition guides.

See [usage and tests in Japanese](QUICKSTART.md).

## How It Works

### Data Flow

```
Narrative Graph → Geometry Composition → Image Prompt
     ↓                    ↓                    ↓
  Events             Camera + Objects      Text Prompt
                          ↕
                    Canvas Editor
```

### Core Components

1. **IR (Intermediate Representation)**
   - `Project` → contains characters, world, scenes
   - `Scene` → contains narrative, geometry, prompt
   - `GeometryComposition` → camera + objects + guides

2. **Logic Modules**
   - `prompt-core.js` → derives tags from geometry/characters/world
   - `narrative-geometry.js` → generates geometry from narrative presets
   - `geometry-adapter.js` → converts between canvas state and IR

3. **UI**
   - `geometry-board.js` → canvas management and visualization
   - `main.js` → application integration

## Customization

### Modifying Project Data

Edit `project-data.js` to change:
- Characters (appearance, role, abilities)
- World setting (atmosphere, genre)
- Scene geometry (positions, camera angles)

### Adding Composition Presets

Add new presets in `narrative-geometry.js`:
```javascript
function makeCustomGeometry(scene, project) {
  return {
    camera: { ... },
    objects: [ ... ],
    guides: []
  };
}
```

## Technical Details

- **No dependencies**: Pure HTML5 Canvas + Vanilla JavaScript
- **Browser compatibility**: Modern browsers with Canvas API support
- **Data format**: JSON-based intermediate representation
- **Architecture**: Layered (IR → Logic → UI)

## License

MIT

## Credits

Based on the multimodal design methodology combining narrative structure, geometric composition, and generative AI prompting.
