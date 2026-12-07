# PhotoCraft 명령 색인 (photocraft-cli 0.23.1 (45066c482, 2026-11-12), 1009개)

`grep -n '키워드' commands_index.md` 로 찾고, 전체 파라미터는 `pcraft.py find <키워드>`.
파라미터는 200자에서 자름. ⛔ = 데스크톱 제어 채널에서 거부(경로를 직접 읽고 쓰는 file.* 등).

## layer (233)

- `layer.addAboveToSelection` — Add Layer Above to Selection  
  `{} (follows the Layers panel's rows; collapsed groups are one row)`
- `layer.addBelowToSelection` — Add Layer Below to Selection  
  `{} (follows the Layers panel's rows; collapsed groups are one row)`
- `layer.align.bottomEdges` — Bottom Edges (Layer › Align)  
  `{"to":"auto|layers|selection|canvas"="auto"} (auto: the active selection's bounds when there is one, however many layers are selected; else one layer aligns to the canvas and several to their combined…`
- `layer.align.horizontalCenters` — Horizontal Centers (Layer › Align)  
  `{"to":"auto|layers|selection|canvas"="auto"} (auto: the active selection's bounds when there is one, however many layers are selected; else one layer aligns to the canvas and several to their combined…`
- `layer.align.leftEdges` — Left Edges (Layer › Align)  
  `{"to":"auto|layers|selection|canvas"="auto"} (auto: the active selection's bounds when there is one, however many layers are selected; else one layer aligns to the canvas and several to their combined…`
- `layer.align.rightEdges` — Right Edges (Layer › Align)  
  `{"to":"auto|layers|selection|canvas"="auto"} (auto: the active selection's bounds when there is one, however many layers are selected; else one layer aligns to the canvas and several to their combined…`
- `layer.align.topEdges` — Top Edges (Layer › Align)  
  `{"to":"auto|layers|selection|canvas"="auto"} (auto: the active selection's bounds when there is one, however many layers are selected; else one layer aligns to the canvas and several to their combined…`
- `layer.align.verticalCenters` — Vertical Centers (Layer › Align)  
  `{"to":"auto|layers|selection|canvas"="auto"} (auto: the active selection's bounds when there is one, however many layers are selected; else one layer aligns to the canvas and several to their combined…`
- `layer.arrange.bringForward` — Bring Forward (Layer › Arrange)  
  `{"layer":id?}`
- `layer.arrange.bringToFront` — Bring to Front (Layer › Arrange)  
  `{"layer":id?}`
- `layer.arrange.reverse` — Reverse (Layer › Arrange)  
  `{}`
- `layer.arrange.sendBackward` — Send Backward (Layer › Arrange)  
  `{"layer":id?}`
- `layer.arrange.sendToBack` — Send to Back (Layer › Arrange)  
  `{"layer":id?}`
- `layer.artboard.addBeside` — Add Artboard Beside  
  `{"layer":id? (default: the active artboard),"side":"left|right|top|bottom"="right","duplicate":bool=false (copy the board with its contents instead of an empty one)} → {layer, rect} (the Artboard tool…`
- `layer.artboard.set` — Edit Artboard  
  `{"layer":id? (default: the active artboard),"x","y","width","height"?|"rect":[x,y,w,h]?,"preset":str?,"background":"white|black|transparent|custom"?,"color":…?,"name":str?,"moveContents":bool=true} → …`
- `layer.combineShapes.excludeOverlappingShapes` — Subtract Shapes at Overlap  
  `{"layer":id?,"subpath":index? (default all but the first)} (no layer/subpath and two or more shape layers selected: merges them into the top-most, whose components above the bottom layer's take the op…`
- `layer.combineShapes.intersectShapeAreas` — Unite Shapes at Overlap  
  `{"layer":id?,"subpath":index? (default all but the first)} (no layer/subpath and two or more shape layers selected: merges them into the top-most, whose components above the bottom layer's take the op…`
- `layer.combineShapes.mergeShapeComponents` — Merge Shape Components  
  `{"layer":id?,"tolerance":px=0.1} (bakes the path operations into plain combined outlines, traced from the exact coverage; no layer and several shape layers selected: merges them into the top-most firs…`
- `layer.combineShapes.subtractFrontShape` — Subtract Front Shape  
  `{"layer":id?,"subpath":index? (default all but the first)} (no layer/subpath and two or more shape layers selected: merges them into the top-most, whose components above the bottom layer's take the op…`
- `layer.combineShapes.unite` — Unite Shapes  
  `{"layer":id?,"subpath":index? (default all but the first)} (no layer/subpath and two or more shape layers selected: merges them into the top-most, whose components above the bottom layer's take the op…`
- `layer.copyCSS` — Copy CSS (Layer)  
  `{"layer":id?} (no layer: the selected layers) → {"css": text, "layers": [id…]}; the app puts the text on the clipboard`
- `layer.copyToDocument` — Copy Layers to Document  
  `{"document":index (destination),"layers":[id,…]?=the source's selected layers,"source":index?=active,"selectionOnly":bool=false (copy selected pixels from one raster layer),"center":bool=false (centre…`
- `layer.createClippingMask` — Create Clipping Mask (Layer)  
  `{"layer":id?} (no layer: every selected layer but the lowest clips to the layer below it)`
- `layer.delete` — Delete Layer (Layer › Delete)  
  `{"layer":id?} (no layer: every selected layer)`
- `layer.delete.hiddenLayers` — Hidden Layers (Layer › Delete)  
  `{}`
- `layer.distribute.bottomEdges` — Bottom Edges (Layer › Distribute)  
  `{}`
- `layer.distribute.horizontalCenters` — Horizontal Centers (Layer › Distribute)  
  `{}`
- `layer.distribute.horizontally` — Horizontally (Layer › Distribute)  
  `{} (equal horizontal gaps)`
- `layer.distribute.leftEdges` — Left Edges (Layer › Distribute)  
  `{}`
- `layer.distribute.rightEdges` — Right Edges (Layer › Distribute)  
  `{}`
- `layer.distribute.topEdges` — Top Edges (Layer › Distribute)  
  `{}`
- `layer.distribute.verticalCenters` — Vertical Centers (Layer › Distribute)  
  `{}`
- `layer.distribute.vertically` — Vertically (Layer › Distribute)  
  `{} (equal vertical gaps)`
- `layer.duplicate` — Duplicate Layer… (Layer)  
  `{"layer":id?,"inPlace":bool=false (artboards: keep the copy on the original instead of beside it),"name":str? (one layer: the copy's name),"document":index|"new"=same document (Photoshop's Destination…`
- `layer.exportAs` — Export As… (Layer)  
  `{"layer":id?,"path":text,"scale":1..1000=100,"resample":"bicubicAutomatic|bicubic|bicubicSmoother|bicubicSharper|bilinear|nearest"="bicubicAutomatic"} (format from the path's extension; the document i…`
- `layer.fill.pattern.set` — Pattern Fill…  
  `{"layer":id|name? (default active; a Pattern Fill layer),"document":id? (reject a stale dialog),"pattern":id|name?,"patternName":name? (then `pattern` is an id; the name is used when no pattern has th…`
- `layer.fill.solidColor.set` — Solid Color…  
  `{"layer":id|name? (default active),"document":id? (reject a stale dialog),"color":"#rrggbb"|"#rrggbbaa"|[r,g,b,a?]|{mode,c:[f32;4],alpha:f32},"cmyk":[c,m,y,k]? (inks 0..1 the colour was picked as: a C…`
- `layer.flattenImage` — Flatten Image (Layer)  
  `{}`
- `layer.frame.convert` — Convert to Frame  
  `{"layer":id?,"name":str?,"width":px?,"height":px?}`
- `layer.frame.fit` — Fit Frame / Content  
  `{"layer":id?,"mode":"contentToFrame|frameToContent"="contentToFrame"}`
- `layer.frame.info` — Frame Info  
  `{"layer":id?}`
- `layer.frame.set` — Frame Properties  
  `{"layer":id?,"transform":[a,b,c,d,x,y]?,"stroke":object|null?,"name":str?}`
- `layer.frame.setContent` — Replace Frame Content  
  `{"layer":id?,"content":id,"copy":bool=false}: a layer dragged into a frame keeps its original size`
- `layer.groupLayers` — Group Layers (Layer)  
  `{"layer":id?,"name":text?,"color":"none|red|orange|yellow|green|seafoam|blue|indigo|magenta|fuchsia|violet|gray"="none","mode":str="passThrough" (blend mode),"opacity":0..100=100 (percent)} (no layer:…`
- `layer.hideLayers` — Hide Layers (Layer)  
  `{"layer":id?} (shows them instead when every targeted layer is already hidden, so ⌘, toggles)`
- `layer.layerContentOptions` — Layer Content Options… (Layer)  
  `{}`
- `layer.layerMask.apply` — Apply (Layer › Layer Mask)  
  `{"layer":id?}`
- `layer.layerMask.delete` — Delete (Layer › Layer Mask)  
  `{"layer":id?}`
- `layer.layerMask.edit` — Edit Layer Mask  
  `{"layer":id? (default active),"document":id? (reject a stale dialog),"density":0..100?,"feather":0..1000? (pixels)} → {layer,density,feather}; at least one property required; mask pixels are preserved`
- `layer.layerMask.enabled` — Disable Layer Mask (Layer › Layer Mask)  
  `{"layer":id?,"enabled":bool? (default: toggle)}`
- `layer.layerMask.fromTransparency` — From Transparency (Layer › Layer Mask)  
  `{"layer":id?}`
- `layer.layerMask.hideAll` — Hide All (Layer › Layer Mask)  
  `{"layer":id?} (no layer: every selected layer that can take a mask)`
- `layer.layerMask.hideSelection` — Hide Selection (Layer › Layer Mask)  
  `{"layer":id?} (no layer: every selected layer that can take a mask)`
- `layer.layerMask.linked` — Unlink Layer Mask (Layer › Layer Mask)  
  `{"layer":id?,"linked":bool? (default: toggle)}`
- `layer.layerMask.moveTo` — Move Layer Mask  
  `{"layer":id? (the mask's layer, default active),"to":id|name (the layer or group it goes to; a recorded step names it),"toOccurrence":n? (which of several layers named `to`, in document order),"copy":…`
- `layer.layerMask.revealAll` — Reveal All (Layer › Layer Mask)  
  `{"layer":id?} (no layer: every selected layer that can take a mask)`
- `layer.layerMask.revealSelection` — Reveal Selection (Layer › Layer Mask)  
  `{"layer":id?} (no layer: every selected layer that can take a mask)`
- `layer.layerStyle.bevelEmboss` — Bevel & Emboss… (Layer › Layer Style)  
  `{"style":"inner|outer|emboss|pillow|stroke","technique":"smooth|chiselHard|chiselSoft","contour":bool,"contourName":name|curve,"contourRange":1..100=50,"contourAntiAlias":bool,"glossContour":name|curv…`
- `layer.layerStyle.blendingOptions` — Blending Options… (Layer › Layer Style)  
  `{"layer":id?,"blend":"normal|multiply|…"?,"opacity":0..100?,"fillOpacity":0..100?,"blendIf":{"channel":"gray|red|green|blue|cyan|…"|index="gray","thisLayer":[black,white]|[blackLo,blackHi,whiteLo,whit…`
- `layer.layerStyle.clear` — Clear Layer Style (Layer › Layer Style)  
  `{"layer":id? (no layer: every selected layer that has a style),"effect":index? (only that effect of "layer", as an effect row dropped on the Layers panel's Delete button)}`
- `layer.layerStyle.colorOverlay` — Color Overlay… (Layer › Layer Style)  
  `{"color":"#rrggbb","opacity":0..100=100,"blend":str,"add":bool}`
- `layer.layerStyle.contours.delete` — Delete Contour  
  `{"name":str} → {deleted, count}`
- `layer.layerStyle.contours.list` — List User Contours  
  `{} → {count, contours:[{name, contour: curve object usable as any `contour` param}]}`
- `layer.layerStyle.contours.load` — Load Contours…  
  `{"path":".shc file"?,"data":base64 bytes?,"mode":"append"|"replace"="append"} → {loaded, count, skipped} (picker menu: Load Contours… / Replace Contours…)`
- `layer.layerStyle.contours.new` — New Contour…  
  `{"contour":name|{"name":str,"points":[[in 0..1,out 0..1],…],"corners":[bool,…]},"name":str?="Contour N"} → {name (made unique, never a standard contour's name), contour, count} (Contour Editor › New…)`
- `layer.layerStyle.contours.save` — Save Contours…  
  `{"path":".shc file"?,"names":[str]?=all} → {count, bytes, path | data (base64 when no path)}`
- `layer.layerStyle.copyLayerStyle` — Copy Layer Style (Layer › Layer Style)  
  `{"layer":id?}`
- `layer.layerStyle.createLayer` — Create Layer (Layer › Layer Style)  
  `{"layer":id?}`
- `layer.layerStyle.defaultFor` — Layer Style Default  
  `{"kind":str} → {"params":{…},"user":bool} (the saved user default, else the factory defaults)`
- `layer.layerStyle.dropShadow` — Drop Shadow… (Layer › Layer Style)  
  `{"color":"#rrggbb","opacity":0..100=75,"blend":str="multiply","angle":deg=120,"useGlobalLight":bool,"distance":px=5,"spread":0..100,"size":px=5,"contour":"Linear|Cone|Cone - Inverted|Cove - Deep|Cove …`
- `layer.layerStyle.globalLight` — Global Light… (Layer › Layer Style)  
  `{"angle":-180..180=120,"altitude":0..90=30}`
- `layer.layerStyle.gradientOverlay` — Gradient Overlay… (Layer › Layer Style)  
  `{"from":"#rrggbb","to":"#rrggbb","stops":[[0..1,"#rrggbb"],.]? (2..256 source stops),"opacityStops":[[0..1,0..100],.]?,"method":"classic|perceptual|linear|smooth"? (Photoshop's interpolation; omitted …`
- `layer.layerStyle.hideAllEffects` — Hide All Effects (Layer › Layer Style)  
  `{}`
- `layer.layerStyle.innerGlow` — Inner Glow… (Layer › Layer Style)  
  `{"color":"#rrggbb","opacity":0..100=75,"blend":str="screen","technique":"softer|precise","source":"edge|center","choke":0..100,"size":px,"range":1..100=50,"contour":name|curve,"antiAlias":bool,"noise"…`
- `layer.layerStyle.innerShadow` — Inner Shadow… (Layer › Layer Style)  
  `{"color":"#rrggbb","opacity":0..100=75,"blend":str,"angle":deg,"distance":px,"choke":0..100,"size":px,"contour":name|curve,"antiAlias":bool,"noise":0..100,"add":bool}`
- `layer.layerStyle.makeDefault` — Make Layer Style Default  
  `{"kind":"stroke|dropShadow|innerShadow|outerGlow|innerGlow|colorOverlay|gradientOverlay|patternOverlay|satin|bevelEmboss","params":{…param set…}} (stores the user default the Layer Style dialog's Rese…`
- `layer.layerStyle.outerGlow` — Outer Glow… (Layer › Layer Style)  
  `{"color":"#rrggbb","opacity":0..100=75,"blend":str="screen","technique":"softer|precise","spread":0..100,"size":px,"range":1..100=50,"contour":name|curve,"antiAlias":bool,"noise":0..100,"add":bool}`
- `layer.layerStyle.pasteLayerStyle` — Paste Layer Style (Layer › Layer Style)  
  `{"layer":id?,"allowGroups":bool=true} (no layer: every selected layer but the Background; false skips groups, refusing if none remain)`
- `layer.layerStyle.patternOverlay` — Pattern Overlay… (Layer › Layer Style)  
  `{"pattern":id|name?=first library pattern,"opacity":0..100=100,"blend":str,"scale":1..1000=100,"angle":deg=0,"link":bool=true,"phaseX":px,"phaseY":px,"add":bool}`
- `layer.layerStyle.replace` — Edit Layer Style  
  `{"layer":id,"effects":[{"kind":"dropShadow|innerShadow|outerGlow|innerGlow|stroke|colorOverlay|gradientOverlay|patternOverlay|satin|bevelEmboss","params":{…layer.layerStyle.<kind> params…},"fx":<effec…`
- `layer.layerStyle.satin` — Satin… (Layer › Layer Style)  
  `{"color":"#rrggbb","opacity":0..100=50,"blend":str,"angle":deg,"distance":px,"size":px,"contour":name|curve,"antiAlias":bool=true,"invert":bool,"add":bool}`
- `layer.layerStyle.scaleEffects` — Scale Effects… (Layer › Layer Style)  
  `{"scale":1..1000=100}`
- `layer.layerStyle.showAllEffects` — Show All Effects  
  `{}`
- `layer.layerStyle.stroke` — Stroke… (Layer › Layer Style)  
  `{"size":px=1,"position":"inside|outside|center","color":"#rrggbb","from":"#rrggbb","to":"#rrggbb","method":"classic|perceptual|linear|smooth"?,"smoothness":0..100=100,"style":str,"angle":deg,"opacity"…`
- `layer.layerStyle.transferEffects` — Move Layer Effects  
  `{"from":id,"to":id,"effect":index? (default: all effects),"copy":bool=false}`
- `layer.linkLayers` — Link Layers (Layer)  
  `{"linked":bool?} (omitted: toggle; explicit true links, false unlinks)`
- `layer.list` — List Layers  
  `{"document":index?,"flat":bool=false} → {"layers":[{"id","name","kind","visible","bounds":[x,y,w,h]|null,"selected","active","children"?}],"activeLayer":id?} (top-down; groups list their "children", o…`
- `layer.lockLayers` — Lock Layers… (Layer)  
  `{"transparency":bool?,"pixels":bool?,"position":bool?,"artboard":bool?,"all":bool?} (none given: toggle lock all)`
- `layer.maskAllObjects` — Mask All Objects (Layer)  
  `{"layer":id?}`
- `layer.matting.colorDecontaminate` — Color Decontaminate… (Layer › Matting)  
  `{"amount":0..100=100,"radius":1..100=4}`
- `layer.matting.defringe` — Defringe… (Layer › Matting)  
  `{"width":1..200=1}`
- `layer.matting.removeBlackMatte` — Remove Black Matte (Layer › Matting)  
  `{}`
- `layer.matting.removeWhiteMatte` — Remove White Matte (Layer › Matting)  
  `{}`
- `layer.mergeDown` — Merge Down (Layer)  
  `{"layer":id?}`
- `layer.mergeGroup` — Merge Group (Layer)  
  `{"layer":id?}`
- `layer.mergeLayers` — Merge Layers (Layer)  
  `{} (one layer selected: Merge Down)`
- `layer.mergeVisible` — Merge Visible (Layer)  
  `{}`
- `layer.moveTo` — Reorder Layer  
  `{"layer":id|{"index":uint}|{"ordinal":"Trgt|Frwr|Bckw|Frnt|Back"}?| "layers":[id,…]?, "target":id|name|{"index":uint},"targetOccurrence":n? (which of several layers named `target`, in document order),…`
- `layer.new.artboard` — Artboard… (Layer › New)  
  `{"rect":[x,y,w,h]? | "x","y","width","height"? (default: canvas size, right of the last board),"preset":"iPhone 14|Web 1920|A4|…"?,"name":str?,"background":"white|black|transparent|custom"="white","co…`
- `layer.new.artboardFromGroup` — Artboard from Group… (Layer › New)  
  `{"layer":id? (a top-level group; default active),"background":…?,"color":[r,g,b]|"#rrggbb"?,"preset":str? (tag only; does not resize),"guideIDs":[int]? (ignored recording metadata),"changeBackground":…`
- `layer.new.artboardFromLayers` — Artboard from Layers… (Layer › New)  
  `{"name":text,"background":"white|black|transparent|custom"="white","color":color,"width":px=0,"height":px=0} (the selected layers; name: empty gives Artboard N; color: for custom; width, height: the b…`
- `layer.new.backgroundFromLayer` — Background From Layer (Layer › New)  
  `{"layer":id?} (the active layer by default; transparent pixels take the background colour and the layer drops to the bottom as the locked Background)`
- `layer.new.frame` — New Frame  
  `{"x":i32,"y":i32,"width":u32,"height":u32,"shape":"rectangle|ellipse|triangle|polygon|custom"="rectangle","sides":3..100=5,"path":object?,"stroke":object|null?,"layer":id?,"name":str?} → {layer,frame:…`
- `layer.new.frameFromLayers` — Frame from Layers (Layer › New)  
  `{name?:str}`
- `layer.new.group` — Group… (Layer › New)  
  `{"name":text?,"color":"none|red|orange|yellow|green|seafoam|blue|indigo|magenta|fuchsia|violet|gray"="none","mode":str="passThrough" (blend mode),"opacity":0..100=100 (percent),"position":"above|below…`
- `layer.new.groupFromLayers` — Group from Layers… (Layer › New)  
  `{"layer":id?,"name":text?,"color":"none|red|orange|yellow|green|seafoam|blue|indigo|magenta|fuchsia|violet|gray"="none","mode":str="passThrough" (blend mode),"opacity":0..100=100 (percent)} (no layer:…`
- `layer.new.layer` — Layer… (Layer › New)  
  `{"name":str?,"clipToPrevious":bool=false (Use Previous Layer to Create Clipping Mask; inside a clip group the layer joins it anyway),"color":"none|red|orange|yellow|green|seafoam|blue|indigo|magenta|f…`
- `layer.new.layerFromBackground` — Layer From Background… (Layer › New)  
  `{"ifPresent":bool=false (true: a document without a Background is left as it is, as a Photoshop action's step needs on an image that opened as a normal layer),"select":bool=true (false: the targeted l…`
- `layer.new.layerViaCopy` — Layer Via Copy (Layer › New)  
  `{}`
- `layer.new.layerViaCut` — Layer Via Cut (Layer › New)  
  `{}`
- `layer.newAdjustmentLayer.blackWhite` — Black & White… (Layer › New Adjustment Layer)  
  `{"reds":-200..300=40,"yellows":-200..300=60,"greens":-200..300=40,"cyans":-200..300=60,"blues":-200..300=20,"magentas":-200..300=80,"tint":bool=false,"tintColor":"#rrggbb"} + {"path":"work"|saved path…`
- `layer.newAdjustmentLayer.brightnessContrast` — Brightness/Contrast… (Layer › New Adjustment Layer)  
  `{"brightness":-150..150=0,"contrast":-50..100=0,"legacy":bool=false} + {"path":"work"|saved path name|{…path}? (the active path: becomes the vector mask; else the selection is the layer mask, or white…`
- `layer.newAdjustmentLayer.channelMixer` — Channel Mixer… (Layer › New Adjustment Layer)  
  `{"red":json,"green":json,"blue":json,"gray":json,"monochrome":bool=false} (per output channel [red %, green %, blue %, constant %] in -200..200; gray = the monochrome mix) + {"path":"work"|saved path …`
- `layer.newAdjustmentLayer.colorBalance` — Color Balance… (Layer › New Adjustment Layer)  
  `{"shadows":json,"midtones":json,"highlights":json,"preserveLuminosity":bool=true} (each tone [cyan-red, magenta-green, yellow-blue] in -100..100) + {"path":"work"|saved path name|{…path}? (the active …`
- `layer.newAdjustmentLayer.colorLookup` — Color Lookup… (Layer › New Adjustment Layer)  
  `{"lut":"none|warm|cool|tealOrange|bleachBypass|fadedFilm|dayForNight|monoContrast|crossProcess"="none","file":text,"interpolation":"trilinear|tetrahedral"="trilinear","dither":bool=false,"data":text,"…`
- `layer.newAdjustmentLayer.curves` — Curves… (Layer › New Adjustment Layer)  
  `{"points":json,"red":json,"green":json,"blue":json,"pencil":bool=false,"smooth":0..10=0,"eyedropper":json} (curves as [[in,out],…] in 0..255, 2..19 points: points = composite; red/green/blue, gray, cy…`
- `layer.newAdjustmentLayer.exposure` — Exposure… (Layer › New Adjustment Layer)  
  `{"exposure":-20..20=0,"offset":-0.5..0.5=0,"gamma":0.01..9.99=1} + {"path":"work"|saved path name|{…path}? (the active path: becomes the vector mask; else the selection is the layer mask, or white wit…`
- `layer.newAdjustmentLayer.gradientMap` — Gradient Map… (Layer › New Adjustment Layer)  
  `{"stops":json,"reverse":bool=false,"dither":bool=false} (stops [[location 0..1, "#rrggbb"], …], 2..64) + {"path":"work"|saved path name|{…path}? (the active path: becomes the vector mask; else the sel…`
- `layer.newAdjustmentLayer.hueSaturation` — Hue/Saturation… (Layer › New Adjustment Layer)  
  `{"hue":-180..180=0,"saturation":-100..100=0,"lightness":-100..100=0,"colorize":bool=false,"reds":json,"yellows":json,"greens":json,"cyans":json,"blues":json,"magentas":json} (per range {"hue","saturat…`
- `layer.newAdjustmentLayer.invert` — Invert (Layer › New Adjustment Layer)  
  `{} + {"path":"work"|saved path name|{…path}? (the active path: becomes the vector mask; else the selection is the layer mask, or white with no selection),"opacity":0..1=1,"name":str?=the adjustment's …`
- `layer.newAdjustmentLayer.levels` — Levels… (Layer › New Adjustment Layer)  
  `{"inBlack":0..253=0,"gamma":0.01..9.99=1,"inWhite":2..255=255,"outBlack":0..255=0,"outWhite":0..255=255,"red":json,"green":json,"blue":json,"eyedropper":json} (top level = composite; per channel {"inB…`
- `layer.newAdjustmentLayer.photoFilter` — Photo Filter… (Layer › New Adjustment Layer)  
  `{"filter":"warming85|warmingLBA|warming81|cooling80|coolingLBB|cooling82|red|orange|yellow|green|cyan|blue|violet|magenta|sepia|deepRed|deepBlue|deepEmerald|deepYellow|underwater","color":"#rrggbb","d…`
- `layer.newAdjustmentLayer.posterize` — Posterize… (Layer › New Adjustment Layer)  
  `{"levels":2..255=4} + {"path":"work"|saved path name|{…path}? (the active path: becomes the vector mask; else the selection is the layer mask, or white with no selection),"opacity":0..1=1,"name":str?=…`
- `layer.newAdjustmentLayer.selectiveColor` — Selective Color… (Layer › New Adjustment Layer)  
  `{"method":"relative|absolute"="relative","colors":"reds|yellows|greens|cyans|blues|magentas|whites|neutrals|blacks"="reds","cyan":-100..100=0,"magenta":-100..100=0,"yellow":-100..100=0,"black":-100..1…`
- `layer.newAdjustmentLayer.threshold` — Threshold… (Layer › New Adjustment Layer)  
  `{"level":1..255=128} + {"path":"work"|saved path name|{…path}? (the active path: becomes the vector mask; else the selection is the layer mask, or white with no selection),"opacity":0..1=1,"name":str?…`
- `layer.newAdjustmentLayer.vibrance` — Vibrance… (Layer › New Adjustment Layer)  
  `{"vibrance":-100..100=0,"saturation":-100..100=0} + {"path":"work"|saved path name|{…path}? (the active path: becomes the vector mask; else the selection is the layer mask, or white with no selection)…`
- `layer.newFillLayer.gradient` — Gradient… (Layer › New Fill Layer)  
  `{"from":"#rrggbb","to":"#rrggbb","angle":deg=90,"style":"linear|radial|angle|reflected|diamond","reverse":bool,"path":"work"|saved path name|{…path}? (the active path: becomes the vector mask; else th…`
- `layer.newFillLayer.pattern` — Pattern… (Layer › New Fill Layer)  
  `{"pattern":id|name?=first library pattern,"patternName":name? (then `pattern` is an id; the name is used when no pattern has that id),"scale":1..1000=100,"angle":deg=0,"link":bool=true,"phase":[x,y]?,…`
- `layer.newFillLayer.solidColor` — Solid Color… (Layer › New Fill Layer)  
  `{"color":"#rrggbb"=foreground,"cmyk":[c,m,y,k]? (inks 0..1 the colour was picked as: a CMYK document's fill holds exactly these; default the foreground's CMYK pick),"path":"work"|saved path name|{…pat…`
- `layer.newLayerBasedSlice` — New Layer Based Slice (Layer)  
  `{"layer":id?,"name":str?,"url":str?,"alt":str?} (follows the layer's bounds with effects) → {slice, rect}`
- `layer.pickAt` — Auto-Select Layer  
  `{"x":px,"y":px,"target":"layer|group"="layer","select":bool=true,"mode":"replace|toggle|add"="replace","moveAutoSelect":bool=false (also skip Position locks),"list":bool=false (return visible layers a…`
- `layer.quickExportAsPng` — Quick Export as PNG (Layer)  
  `{"layer":id?,"path":text}`
- `layer.rasterize.allLayers` — All Layers (Layer › Rasterize)  
  `{}`
- `layer.rasterize.fillContent` — Fill Content (Layer › Rasterize)  
  `{"layer":id?} (no layer: every selected layer it applies to)`
- `layer.rasterize.layer` — Layer (Layer › Rasterize)  
  `{"layer":id?} (no layer: every selected layer it applies to)`
- `layer.rasterize.layerStyle` — Layer Style (Layer › Rasterize)  
  `{"layer":id?} (no layer: every selected layer with effects; bakes the effects, fill opacity and masks into the pixels)`
- `layer.rasterize.shape` — Rasterize Shape  
  `{"layer":id?} (no layer: every selected shape layer)`
- `layer.rasterize.smartObject` — Smart Object (Layer › Rasterize)  
  `{"layer":id?} (no layer: every selected layer it applies to)`
- `layer.rasterize.type` — Type (Layer › Rasterize)  
  `{"layer":id?} (no layer: every selected layer it applies to)`
- `layer.rasterize.vectorMask` — Rasterize Vector Mask  
  `{"layer":id?} (multiplied into the layer mask)`
- `layer.rasterize.video` — Video (Layer › Rasterize)  
  `{} → {}`
- `layer.releaseClippingMask` — Release Clipping Mask (Layer)  
  `{"layer":id?} (no layer: every selected layer)`
- `layer.removeBackground` — Remove Background  
  `{"layer":id?,"sampleAllLayers":bool=false,"refine":bool=true} → {layer,bounds} (adds a layer mask from Select Subject; the Background becomes a normal layer)`
- `layer.renameLayer` — Rename Layer (Layer)  
  `{"layer":id?,"name":str}`
- `layer.select` — Select Layer  
  `{"layer":id|str|{"index":uint}|{"ordinal":"Trgt|Frwr|Bckw|Frnt|Back"} | "name":str,"occurrence":index?,"mode":"replace|toggle|range|add|remove"="replace"} (typed references use the recorded full layer…`
- `layer.selectAbove` — Select Layer Above  
  `{} (follows the Layers panel's rows; collapsed groups are one row)`
- `layer.selectBelow` — Select Layer Below  
  `{} (follows the Layers panel's rows; collapsed groups are one row)`
- `layer.selectBottom` — Select Bottom Layer  
  `{} (follows the Layers panel's rows; collapsed groups are one row)`
- `layer.selectInRect` — Select Layers in Marquee  
  `{"x":px,"y":px,"width":px,"height":px,"target":"layer|group"="layer","mode":"replace|add"="replace","moveAutoSelect":bool=false (also skip effective Position locks),"clearOnEmpty":bool=false (clear on…`
- `layer.selectLinkedLayers` — Select Linked Layers (Layer)  
  `{}`
- `layer.selectTop` — Select Top Layer  
  `{} (follows the Layers panel's rows; collapsed groups are one row)`
- `layer.setAdjustment` — Adjustment Properties  
  `{"layer":id?, …params of that adjustment kind} (Levels, Curves: "eyedropper":{"point":"black|gray|white","at":[x,y],"size":1..101=1} or {"point",…,"color":[r,g,b] 0..1} = the Properties panel's Set Bl…`
- `layer.setEffectsExpanded` — Expand/Collapse Effects  
  `{"layer":id?,"expanded":bool?,"all":bool?} (no expanded: toggle; all: every layer with effects or smart filters; view state, not an undo step)`
- `layer.setEffectsVisible` — Show/Hide Effects  
  `{"layer":id?,"index":n?,"visible":bool?} (no index: all of the layer's effects, the "Effects" row; index: the effect at that position in the layer's list; no visible: toggle)`
- `layer.setExpanded` — Expand/Collapse Group  
  `{"layer":id?,"expanded":bool?,"all":bool?} (no expanded: toggle; all: every group; not an undo step)`
- `layer.setLabelColor` — Layer Color  
  `{"color":"none|red|orange|yellow|green|seafoam|blue|indigo|magenta|fuchsia|violet|gray","layer":id|name|{"background":true}?} (no layer: selected layers; groups include descendants)`
- `layer.setProps` — Layer Properties  
  `{"layer":id?,"layers":[id,…]? (the same change to each, one step: the Layers panel's controls with several layers selected),"name":str? (one layer only),"visible":bool?,"opacity":0..1?,"fill":0..1?,"b…`
- `layer.showLayers` — Show Layers  
  `{"layer":id?}`
- `layer.showOnly` — Show Only This Layer  
  `{"layer":id?} → {shownAlone} (⌥-click a layer's eye; again restores the other layers' visibility)`
- `layer.smartFilter.blendingOptions` — Blending Options… (Layer › Smart Filter)  
  `{"layer":id?,"index":u32? (0 = bottom; default top),"blend":str?,"opacity":0..1?}`
- `layer.smartFilter.clearSmartFilters` — Clear Smart Filters (Layer › Smart Filter)  
  `{"layer":id?}`
- `layer.smartFilter.delete` — Delete Smart Filter  
  `{"layer":id?,"index":u32?}`
- `layer.smartFilter.deleteFilterMask` — Delete Filter Mask (Layer › Smart Filter)  
  `{"layer":id?,"ifPresent":bool=false (true: a smart object without a filter mask is left as it is, as a Photoshop action's step needs where Photoshop added the mask by default)}`
- `layer.smartFilter.disableFilterMask` — Disable Filter Mask (Layer › Smart Filter)  
  `{"layer":id?,"enabled":bool? (default: toggle)}`
- `layer.smartFilter.disableSmartFilters` — Disable Smart Filters (Layer › Smart Filter)  
  `{"layer":id?,"enabled":bool? (default: toggle)}`
- `layer.smartFilter.move` — Move Smart Filter  
  `{"layer":id?,"index":u32?,"to":u32}`
- `layer.smartFilter.setParams` — Edit Smart Filter  
  `{"layer":id?,"index":u32?,"params":{…} (merged),"replace":bool=false (params replace the stored ones instead)}`
- `layer.smartFilter.setVisible` — Show/Hide Smart Filter  
  `{"layer":id?,"index":u32?,"visible":bool? (default: toggle)}`
- `layer.smartFilter.transfer` — Move or Copy Smart Filters  
  `{"from":id,"to":id,"filter":u32? (default: all, with the filter mask),"copy":bool=false}`
- `layer.smartObjects.convertToEmbedded` — Embed Linked (Layer › Smart Objects)  
  `{"layer":id?}`
- `layer.smartObjects.convertToLayers` — Convert to Layers (Layer › Smart Objects)  
  `{"layer":id?} (contents unpacked at the placement: one layer, or a group named after the smart object; smart filters are discarded)`
- `layer.smartObjects.convertToLinked` — Convert to Linked… (Layer › Smart Objects)  
  `{"layer":id?,"path":str} (writes the contents there)`
- `layer.smartObjects.convertToSmartObject` — Convert to Smart Object (Layer › Smart Objects)  
  `{"layer":id?} (default: combine selected layers)`
- `layer.smartObjects.editContents` — Edit Contents (Layer › Smart Objects)  
  `{"layer":id?} → opens the contents as a new document; saving (layer.smartObjects.saveContents) or closing it updates the smart object`
- `layer.smartObjects.embedAllLinked` — Embed All Linked (Layer › Smart Objects)  
  `{} (every linked smart object of the active document becomes embedded in one history step; a linked file that can't be read refuses the whole step and the error names it) -> {embedded: [layer ids]}`
- `layer.smartObjects.exportContents` — Export Contents… (Layer › Smart Objects)  
  `{"layer":id?,"path":str (another extension than the contents' own exports them in that format)}`
- `layer.smartObjects.exportSvg` — Export SVG Contents  
  `{"layer":id?} → {document,svg?|sourceBase64?,extension,sourceSize,fingerprint,contentsId}`
- `layer.smartObjects.newSmartObjectViaCopy` — New Smart Object via Copy (Layer › Smart Objects)  
  `{"layer":id?}`
- `layer.smartObjects.perspectiveWarp` — Perspective Warp  
  `{"planes":[{"src":[[x,y]×4],"dst":[[x,y]×4]}…] (corners clockwise from top-left; corners that coincide in src are linked),"straighten":"horizontal|vertical|auto"?,"interpolation":"bicubic|bilinear|nea…`
- `layer.smartObjects.puppetWarp` — Puppet Warp  
  `{"pins":[{"src":[x,y],"dst":[x,y],"rotate":deg?,"depth":n?}…],"mode":"rigid|normal|distort"="normal","density":"fewer|normal|more"="normal","expansion":px=2,"interpolation":"bicubic|bilinear|nearest",…`
- `layer.smartObjects.rasterize` — Rasterize (Layer › Smart Objects)  
  `{"layer":id?}`
- `layer.smartObjects.relinkToFile` — Relink to File… (Layer › Smart Objects)  
  `{"layer":id?,"path":str}`
- `layer.smartObjects.replaceContents` — Replace Contents… (Layer › Smart Objects)  
  `{"layer":id?,"path":str}`
- `layer.smartObjects.resetTransform` — Reset Transform (Layer › Smart Objects)  
  `{"layer":id?} (the placement returns to 100 % of the current contents' own size with rotation, skew, Distort, Perspective and the Warp cleared, centred on the average of the placement's four corners; …`
- `layer.smartObjects.revealInFinder` — Reveal in Finder (Layer › Smart Objects)  
  `{"dryRun":bool=false}`
- `layer.smartObjects.saveContents` — Save Contents  
  `{} (in an Edit Contents document)`
- `layer.smartObjects.stackMode.entropy` — Entropy (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.kurtosis` — Kurtosis (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.maximum` — Maximum (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.mean` — Mean (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.median` — Median (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.minimum` — Minimum (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.none` — None (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.range` — Range (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.skewness` — Skewness (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.standardDeviation` — Standard Deviation (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.summation` — Summation (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.stackMode.variance` — Variance (Layer › Smart Objects › Stack Mode)  
  `{"layer":id?}`
- `layer.smartObjects.updateAllModifiedContent` — Update All Modified Content (Layer › Smart Objects)  
  `{}`
- `layer.smartObjects.updateChanged` — Update Changed Linked Content  
  `{} — re-render the active document's linked smart objects whose files changed on disk since they were last seen (size or modification time); the desktop app does this by itself every two seconds, as P…`
- `layer.smartObjects.updateModifiedContent` — Update Modified Content (Layer › Smart Objects)  
  `{"layer":id?}`
- `layer.smartObjects.updateSvg` — Update SVG Contents  
  `{"document":id,"layer":id,"svg":"<svg …>","fingerprint":"original BLAKE3 hex","contentsId":id} → {layer,contentsId,fingerprint,updated}`
- `layer.smartObjects.updateVectorSource` — Update Vector Contents  
  `{"document":id,"layer":id,"sourceBase64":"native bytes","extension":"ai|pdf|eps","previewSvg":"bounded display SVG","fingerprint":"original BLAKE3 hex","contentsId":id}`
- `layer.smartObjects.warp` — Warp  
  `{"layer":id?,"rect":[x0,y0,x1,y1]? (warp box; default = layer content ∩ selection),"style":"custom|none|arc|arcLower|arcUpper|arch|bulge|shellLower|shellUpper|flag|wave|fish|rise|fisheye|inflate|squee…`
- `layer.stampDown` — Stamp Down  
  `{} → {layer} (a copy of the active layer merged into the pixel layer below; several selected: into a new layer above them)`
- `layer.stampVisible` — Stamp Visible  
  `{} → {layer} (visible layers merged into a new layer above the active one, or into the active one if it is an empty pixel layer)`
- `layer.toggleLockTransparency` — Lock Transparent Pixels  
  `{"layer":id?} (toggles; several layers selected: locks them all unless every one is locked)`
- `layer.toggleMaskOverlay` — Toggle Layer Mask Overlay  
  `{"layer":id?} (shows or hides the active layer's mask as a rubylith over the composite, the `\` key; red at 50% unless Layer Mask Display Options, channel.options {"channel":"mask"}, set it; view stat…`
- `layer.translate` — Move Layer  
  `{"layer":id?,"dx":i32,"dy":i32,"units":"px"|"pt"="px" (pt: points, whole pixels at the document's resolution),"target":"pixels"|"mask"="pixels","selection":bool=false,"wrap":bool=false,"nest":bool=fal…`
- `layer.ungroupLayers` — Ungroup Layers (Layer)  
  `{"layer":id?}`
- `layer.vectorMask.add` — Add Vector Mask (Layer › Vector Mask)  
  `{"layer":id?,"path":{…}? | "name":str|"work"? (copy a document path),"hide":bool=false (Hide All = inverted)} → vector mask info. Without a path the mask reveals all.`
- `layer.vectorMask.currentPath` — Vector Mask: Current Path  
  `{"layer":id?,"name":str|"work"="work"}`
- `layer.vectorMask.delete` — Delete Vector Mask (Layer › Vector Mask)  
  `{"layer":id?}`
- `layer.vectorMask.edit` — Edit Vector Mask  
  `{"layer":id?,"path":{…}?,"enabled":bool?,"linked":bool?,"density":0..100?,"feather":0..1000? (pixels),"invert":true?}. On a shape layer (whose path is its vector mask) only density and feather apply: …`
- `layer.vectorMask.enabled` — Enable Vector Mask  
  `{"layer":id?,"enabled":bool? (default: toggle)}`
- `layer.vectorMask.fromPath` — Vector Mask from Current Path (Layer › Vector Mask)  
  `{"layer":id?,"name":str|"work"="work"}`
- `layer.vectorMask.hideAll` — Vector Mask: Hide All  
  `{"layer":id?}`
- `layer.vectorMask.info` — Vector Mask Info  
  `{"layer":id?} → {layer,path,enabled,linked,density,feather}`
- `layer.vectorMask.linked` — Link Vector Mask  
  `{"layer":id?,"linked":bool? (default: toggle)}`
- `layer.vectorMask.revealAll` — Vector Mask: Reveal All  
  `{"layer":id?}`
- `layer.videoLayers.deleteFrame` — Delete Frame (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.duplicateFrame` — Duplicate Frame (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.insertBlankFrame` — Insert Blank Frame (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.interpretFootage` — Interpret Footage… (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.newBlankVideoLayer` — New Blank Video Layer (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.newVideoLayerFromFile` — New Video Layer from File… (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.rasterize` — Rasterize (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.reloadFrame` — Reload Frame (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.replaceFootage` — Replace Footage… (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.restoreAllFrames` — Restore All Frames (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.restoreFrame` — Restore Frame (Layer › Video Layers)  
  `{} → {}`
- `layer.videoLayers.showAlteredVideo` — Show Altered Video (Layer › Video Layers)  
  `{} → {}`
- `layer.xmpMetadata` — Layer XMP Metadata  
  `{"layer":id?,"rawData":string|null?} → {"layer","rawData","changed"} (no layer: the active layer; no rawData: read it; a string sets the layer's XMP packet, null removes it; as Photoshop's layer.xmpMe…`

## filter (124)

- `filter.adaptiveWideAngle` — Adaptive Wide Angle… (Filter)  
  `{"model":"auto|fisheye|perspective|fullSpherical","focalLength":0..200=0,"cropFactor":0.1..10=1,"scale":50..150=100,"constraints":[{"a":[x,y],"b":[x,y],"orientation":"free|horizontal|vertical"}]}`
- `filter.blur.average` — Average (Filter › Blur)  
  `{}`
- `filter.blur.blur` — Blur (Filter › Blur)  
  `{}`
- `filter.blur.blurMore` — Blur More (Filter › Blur)  
  `{}`
- `filter.blur.boxBlur` — Box Blur… (Filter › Blur)  
  `{"radius":1..2000=1}`
- `filter.blur.gaussianBlur` — Gaussian Blur… (Filter › Blur)  
  `{"radius":0.1..1000=1}`
- `filter.blur.lensBlur` — Lens Blur… (Filter › Blur)  
  `{"radius":0..100=15,"shape":"hexagon|triangle|square|pentagon|heptagon|octagon","bladeCurvature":0..100=0,"rotation":0..360=0,"depthMap":"none|transparency|layerMask|channel","depthChannel":index|name…`
- `filter.blur.motionBlur` — Motion Blur… (Filter › Blur)  
  `{"angle":-360..360=0,"distance":1..2000=10}`
- `filter.blur.radialBlur` — Radial Blur… (Filter › Blur)  
  `{"amount":1..100=10,"method":"spin|zoom","quality":"draft|good|best"="good","centerX":0..1=0.5,"centerY":0..1=0.5}`
- `filter.blur.shapeBlur` — Shape Blur… (Filter › Blur)  
  `{"radius":5..1000=10,"shape":"circle|ring|square|diamond|triangle|hexagon|star|heart|cross","shapeId":str?,"shapeName":str?,"shapePath":json?,"shapeOriginType":9? (recorded ATN metadata)} (custom shap…`
- `filter.blur.smartBlur` — Smart Blur… (Filter › Blur)  
  `{"radius":0.1..100=3,"threshold":0.1..100=25,"quality":"high|medium|low","mode":"normal|edgeOnly|overlayEdge"}`
- `filter.blur.surfaceBlur` — Surface Blur… (Filter › Blur)  
  `{"radius":1..100=5,"threshold":2..255=15}`
- `filter.blurGallery.fieldBlur` — Field Blur… (Filter › Blur Gallery)  
  `{"blur":0..500=15,"centerX":0..1=0.5,"centerY":0..1=0.5,"pins":json}`
- `filter.blurGallery.irisBlur` — Iris Blur… (Filter › Blur Gallery)  
  `{"blur":0..500=15,"centerX":0..1=0.5,"centerY":0..1=0.5,"radiusX":0.01..1=0.35,"radiusY":0.01..1=0.25,"angle":-180..180=0,"roundness":0..100=0,"feather":0..0.99=0.5,"pins":json}`
- `filter.blurGallery.pathBlur` — Path Blur… (Filter › Blur Gallery)  
  `{"speed":0..500=50,"taper":0..100=0,"startX":0..1=0.2,"startY":0..1=0.5,"endX":0..1=0.8,"endY":0..1=0.5,"paths":json}`
- `filter.blurGallery.spinBlur` — Spin Blur… (Filter › Blur Gallery)  
  `{"blurAngle":0..360=15,"centerX":0..1=0.5,"centerY":0..1=0.5,"radiusX":0.01..1=0.3,"radiusY":0.01..1=0.3,"angle":-180..180=0,"pins":json}`
- `filter.blurGallery.tiltShift` — Tilt-Shift… (Filter › Blur Gallery)  
  `{"blur":0..500=15,"centerX":0..1=0.5,"centerY":0..1=0.5,"angle":-90..90=0,"focus":0..1=0.1,"transition":0.01..1=0.15}`
- `filter.cameraRaw` — RAW Develop Filter… (Filter)  
  `{"temperature":-100..100=0,"tint":-100..100=0,"exposure":-5..5=0,"contrast":-100..100=0,"highlights":-100..100=0,"shadows":-100..100=0,"whites":-100..100=0,"blacks":-100..100=0,"texture":-100..100=0,"…`
- `filter.convertForSmartFilters` — Convert for Smart Filters (Filter)  
  `{"layer":id?} (default: combine selected layers)`
- `filter.distort.displace` — Displace… (Filter › Distort)  
  `{"horizontal":-999..999=10,"vertical":-999..999=10,"fit":"stretch|tile","undefinedAreas":"repeat|wrap","mapDocument":doc,"mapPath":text,"mapLayer":json}`
- `filter.distort.pinch` — Pinch… (Filter › Distort)  
  `{"amount":-100..100=50}`
- `filter.distort.polarCoordinates` — Polar Coordinates… (Filter › Distort)  
  `{"mode":"rectangularToPolar|polarToRectangular"}`
- `filter.distort.ripple` — Ripple… (Filter › Distort)  
  `{"amount":-999..999=100,"size":"small|medium|large"}`
- `filter.distort.shear` — Shear… (Filter › Distort)  
  `{"amount":-100..100=0,"undefinedAreas":"wrap|repeat","points":json}`
- `filter.distort.spherize` — Spherize… (Filter › Distort)  
  `{"amount":-100..100=100,"mode":"normal|horizontalOnly|verticalOnly"}`
- `filter.distort.twirl` — Twirl… (Filter › Distort)  
  `{"angle":-999..999=50}`
- `filter.distort.wave` — Wave… (Filter › Distort)  
  `{"generators":1..999=5,"wavelengthMin":1..998=10,"wavelengthMax":2..999=120,"amplitudeMin":1..998=5,"amplitudeMax":1..999=35,"type":"sine|triangle|square","undefinedAreas":"wrap|repeat","seed":u32=0}`
- `filter.distort.zigZag` — ZigZag… (Filter › Distort)  
  `{"amount":-100..100=10,"ridges":0..20=5,"style":"pondRipples|outFromCenter|aroundCenter"}`
- `filter.filterGallery` — Filter Gallery… (Filter)  
  `{"effects":json,"foreground":json,"background":json,"list":bool}`
- `filter.gallery.accentedEdges` — Accented Edges  
  `{"edgeWidth":1..14=2,"edgeBrightness":0..50=38,"smoothness":1..15=5}`
- `filter.gallery.angledStrokes` — Angled Strokes  
  `{"directionBalance":0..100=50,"strokeLength":3..50=15,"sharpness":0..10=3}`
- `filter.gallery.basRelief` — Bas Relief  
  `{"detail":1..15=13,"smoothness":1..15=3,"light":"bottom|bottomLeft|left|topLeft|top|topRight|right|bottomRight","foreground":json,"background":json}`
- `filter.gallery.chalkCharcoal` — Chalk & Charcoal  
  `{"charcoalArea":0..20=6,"chalkArea":0..20=6,"strokePressure":0..5=1,"foreground":json,"background":json}`
- `filter.gallery.charcoal` — Charcoal  
  `{"charcoalThickness":1..7=1,"detail":0..5=5,"lightDarkBalance":0..100=50,"foreground":json,"background":json}`
- `filter.gallery.chrome` — Chrome  
  `{"detail":0..10=4,"smoothness":0..10=7}`
- `filter.gallery.coloredPencil` — Colored Pencil  
  `{"pencilWidth":1..24=4,"strokePressure":0..15=8,"paperBrightness":0..50=25}`
- `filter.gallery.conteCrayon` — Conté Crayon  
  `{"foregroundLevel":1..15=11,"backgroundLevel":1..15=7,"texture":"canvas|brick|burlap|sandstone","scaling":50..200=100,"relief":0..50=4,"light":"top|topRight|right|bottomRight|bottom|bottomLeft|left|to…`
- `filter.gallery.craquelure` — Craquelure  
  `{"crackSpacing":2..100=15,"crackDepth":0..10=6,"crackBrightness":0..10=9}`
- `filter.gallery.crosshatch` — Crosshatch  
  `{"strokeLength":3..50=9,"sharpness":0..20=6,"strength":1..3=1}`
- `filter.gallery.cutout` — Cutout  
  `{"numberOfLevels":2..8=4,"edgeSimplicity":0..10=4,"edgeFidelity":1..3=2}`
- `filter.gallery.darkStrokes` — Dark Strokes  
  `{"balance":0..10=5,"blackIntensity":0..10=6,"whiteIntensity":0..10=2}`
- `filter.gallery.diffuseGlow` — Diffuse Glow  
  `{"graininess":0..10=6,"glowAmount":0..20=10,"clearAmount":0..20=15,"background":json}`
- `filter.gallery.dryBrush` — Dry Brush  
  `{"brushSize":0..10=2,"brushDetail":0..10=8,"texture":1..3=1}`
- `filter.gallery.filmGrain` — Film Grain  
  `{"grain":0..20=4,"highlightArea":0..20=0,"intensity":0..10=10}`
- `filter.gallery.fresco` — Fresco  
  `{"brushSize":0..10=2,"brushDetail":0..10=8,"texture":1..3=1}`
- `filter.gallery.glass` — Glass  
  `{"distortion":0..20=5,"smoothness":1..15=3,"texture":"frosted|blocks|canvas|tinyLens","scaling":50..200=100,"invert":bool}`
- `filter.gallery.glowingEdges` — Glowing Edges  
  `{"edgeWidth":1..14=2,"edgeBrightness":0..20=6,"smoothness":1..15=5}`
- `filter.gallery.grain` — Grain  
  `{"intensity":0..100=40,"contrast":0..100=50,"grainType":"regular|soft|sprinkles|clumped|contrasty|enlarged|stippled|horizontal|vertical|speckle","foreground":json,"background":json}`
- `filter.gallery.graphicPen` — Graphic Pen  
  `{"strokeLength":1..15=15,"lightDarkBalance":0..100=50,"strokeDirection":"rightDiagonal|horizontal|leftDiagonal|vertical","foreground":json,"background":json}`
- `filter.gallery.halftonePattern` — Halftone Pattern  
  `{"size":1..12=1,"contrast":0..50=5,"patternType":"dot|circle|line","foreground":json,"background":json}`
- `filter.gallery.inkOutlines` — Ink Outlines  
  `{"strokeLength":1..50=4,"darkIntensity":0..50=20,"lightIntensity":0..50=10}`
- `filter.gallery.mosaicTiles` — Mosaic Tiles  
  `{"tileSize":2..100=12,"groutWidth":1..15=3,"lightenGrout":0..10=9}`
- `filter.gallery.neonGlow` — Neon Glow  
  `{"glowSize":-24..24=5,"glowBrightness":0..50=15,"glowColor":json}`
- `filter.gallery.notePaper` — Note Paper  
  `{"imageBalance":0..50=25,"graininess":0..20=10,"relief":0..25=11,"foreground":json,"background":json}`
- `filter.gallery.oceanRipple` — Ocean Ripple  
  `{"rippleSize":1..15=9,"rippleMagnitude":0..20=9}`
- `filter.gallery.paintDaubs` — Paint Daubs  
  `{"brushSize":1..50=8,"sharpness":0..40=7,"brushType":"simple|lightRough|darkRough|wideSharp|wideBlurry|sparkle"}`
- `filter.gallery.paletteKnife` — Palette Knife  
  `{"strokeSize":1..50=25,"strokeDetail":1..3=3,"softness":0..10=0}`
- `filter.gallery.patchwork` — Patchwork  
  `{"squareSize":0..10=4,"relief":0..25=8}`
- `filter.gallery.photocopy` — Photocopy  
  `{"detail":1..24=7,"darkness":1..50=8,"foreground":json,"background":json}`
- `filter.gallery.plaster` — Plaster  
  `{"imageBalance":0..50=20,"smoothness":1..15=2,"light":"top|topRight|right|bottomRight|bottom|bottomLeft|left|topLeft","foreground":json,"background":json}`
- `filter.gallery.plasticWrap` — Plastic Wrap  
  `{"highlightStrength":0..20=15,"detail":1..15=9,"smoothness":1..15=7}`
- `filter.gallery.posterEdges` — Poster Edges  
  `{"edgeThickness":0..10=2,"edgeIntensity":0..10=1,"posterization":0..6=2}`
- `filter.gallery.reticulation` — Reticulation  
  `{"density":0..50=12,"foregroundLevel":0..50=40,"backgroundLevel":0..50=5,"foreground":json,"background":json}`
- `filter.gallery.roughPastels` — Rough Pastels  
  `{"strokeLength":0..40=6,"strokeDetail":1..20=4,"texture":"canvas|brick|burlap|sandstone","scaling":50..200=100,"relief":0..50=20,"light":"bottom|bottomLeft|left|topLeft|top|topRight|right|bottomRight"…`
- `filter.gallery.smudgeStick` — Smudge Stick  
  `{"strokeLength":0..10=2,"highlightArea":0..20=0,"intensity":0..10=10}`
- `filter.gallery.spatter` — Spatter  
  `{"sprayRadius":0..25=10,"smoothness":1..15=5}`
- `filter.gallery.sponge` — Sponge  
  `{"brushSize":0..10=2,"definition":0..25=12,"smoothness":1..15=5}`
- `filter.gallery.sprayedStrokes` — Sprayed Strokes  
  `{"strokeLength":0..20=12,"sprayRadius":0..25=7,"strokeDirection":"rightDiagonal|horizontal|leftDiagonal|vertical"}`
- `filter.gallery.stainedGlass` — Stained Glass  
  `{"cellSize":2..50=10,"borderThickness":1..20=4,"lightIntensity":0..10=3,"foreground":json}`
- `filter.gallery.stamp` — Stamp  
  `{"lightDarkBalance":0..50=25,"smoothness":1..50=5,"foreground":json,"background":json}`
- `filter.gallery.sumiE` — Sumi-e  
  `{"strokeWidth":3..15=10,"strokePressure":0..15=2,"contrast":0..40=16}`
- `filter.gallery.texturizer` — Texturizer  
  `{"texture":"canvas|brick|burlap|sandstone","scaling":50..200=100,"relief":0..50=4,"light":"top|topRight|right|bottomRight|bottom|bottomLeft|left|topLeft","invert":bool}`
- `filter.gallery.tornEdges` — Torn Edges  
  `{"imageBalance":0..50=25,"smoothness":1..15=11,"contrast":1..25=17,"foreground":json,"background":json}`
- `filter.gallery.underpainting` — Underpainting  
  `{"brushSize":0..40=6,"textureCoverage":0..40=16,"texture":"canvas|brick|burlap|sandstone","scaling":50..200=100,"relief":0..50=4,"light":"top|topRight|right|bottomRight|bottom|bottomLeft|left|topLeft"…`
- `filter.gallery.waterPaper` — Water Paper  
  `{"fiberLength":3..50=15,"brightness":0..100=60,"contrast":0..100=80}`
- `filter.gallery.watercolor` — Watercolor  
  `{"brushDetail":1..14=9,"shadowIntensity":0..10=1,"texture":1..3=1}`
- `filter.lastFilter` — Last Filter (Filter)  
  `{}`
- `filter.lensCorrection` — Lens Correction… (Filter)  
  `{"profile":"none|auto|generic","focalLength":mm=0,"correctDistortion":bool=true,"correctVignette":bool=true,"correctCA":bool=true,"autoScale":bool=false,"distortion":-100..100=0,"redCyan":-100..100=0,…`
- `filter.liquify` — Liquify… (Filter)  
  `{"strokes":[{"tool":"forwardWarp|reconstruct|smooth|twirlCw|twirlCcw|pucker|bloat|pushLeft|freeze|thaw|lassoMask|reconstructAll","size":px=100,"density":0-100=50,"pressure":0-100=100,"rate":0-100=80,"…`
- `filter.noise.addNoise` — Add Noise… (Filter › Noise)  
  `{"amount":0.1..400=12.5,"distribution":"uniform|gaussian","monochromatic":bool,"seed":u32=0}`
- `filter.noise.despeckle` — Despeckle (Filter › Noise)  
  `{}`
- `filter.noise.dustAndScratches` — Dust & Scratches… (Filter › Noise)  
  `{"radius":1..500=1,"threshold":0..255=0}`
- `filter.noise.median` — Median… (Filter › Noise)  
  `{"radius":1..500=1}`
- `filter.noise.reduceNoise` — Reduce Noise… (Filter › Noise)  
  `{"strength":0..10=6,"preserveDetails":0..100=60,"reduceColorNoise":0..100=45,"sharpenDetails":0..100=25,"removeJpegArtifact":bool}`
- `filter.other.colorToAlpha` — Color to Alpha… (Filter › Other)  
  `{"color":color=#ffffff,"transparencyThreshold":0..1=0,"opacityThreshold":0..1=1}`
- `filter.other.custom` — Custom… (Filter › Other)  
  `{"kernel":int[25],"scale":1..9999=1,"offset":-9999..9999=0}`
- `filter.other.highPass` — High Pass… (Filter › Other)  
  `{"radius":0.1..1000=10}`
- `filter.other.hsbHsl` — HSB/HSL (Filter › Other)  
  `{"inputMode":"rgb|hsb|hsl","rowOrder":"hsb|hsl|rgb"}`
- `filter.other.maximum` — Maximum… (Filter › Other)  
  `{"radius":0.2..500=1,"preserve":"squareness|roundness"}`
- `filter.other.minimum` — Minimum… (Filter › Other)  
  `{"radius":0.2..500=1,"preserve":"squareness|roundness"}`
- `filter.other.offset` — Offset… (Filter › Other)  
  `{"horizontal":px=0,"vertical":px=0,"undefinedAreas":"wrap|repeat|transparent"}`
- `filter.pixelate.colorHalftone` — Color Halftone… (Filter › Pixelate)  
  `{"maxRadius":4..127=8,"channel1":-360..360=108,"channel2":-360..360=162,"channel3":-360..360=90,"channel4":-360..360=45}`
- `filter.pixelate.crystallize` — Crystallize… (Filter › Pixelate)  
  `{"cellSize":3..300=10,"seed":u32=0}`
- `filter.pixelate.facet` — Facet (Filter › Pixelate)  
  `{}`
- `filter.pixelate.fragment` — Fragment (Filter › Pixelate)  
  `{}`
- `filter.pixelate.mezzotint` — Mezzotint… (Filter › Pixelate)  
  `{"type":"fineDots|mediumDots|grainyDots|coarseDots|shortLines|mediumLines|longLines|shortStrokes|mediumStrokes|longStrokes","seed":u32=0}`
- `filter.pixelate.mosaic` — Mosaic… (Filter › Pixelate)  
  `{"cellSize":2..200=10}`
- `filter.pixelate.pointillize` — Pointillize… (Filter › Pixelate)  
  `{"cellSize":3..300=5,"seed":u32=0,"background":json}`
- `filter.render.clouds` — Clouds (Filter › Render)  
  `{"seed":u32=0,"foreground":json,"background":json}`
- `filter.render.differenceClouds` — Difference Clouds (Filter › Render)  
  `{"seed":u32=0,"foreground":json,"background":json}`
- `filter.render.fibers` — Fibers… (Filter › Render)  
  `{"variance":1..64=16,"strength":1..64=4,"seed":u32=0,"foreground":json,"background":json}`
- `filter.render.flame` — Flame… (Filter › Render)  
  `{"flameType":"oneFlameAlongPath|multipleFlamesAlongPath|multipleFlamesPathDirections|multipleFlamesVariousLength|candleLight|multipleFlamesOneDirection","length":1..1000=150,"randomizeLength":bool,"wi…`
- `filter.render.lensFlare` — Lens Flare… (Filter › Render)  
  `{"brightness":10..300=100,"centerX":0..1=0.5,"centerY":0..1=0.5,"lens":"zoom|prime35|prime105|moviePrime"} (normalized centre: 0..1 is the canvas; agents and actions may pass values outside it, which …`
- `filter.render.lightingEffects` — Lighting Effects… (Filter › Render)  
  `{"lightType":"spot|point|infinite","intensity":-100..100=75,"lightX":0..1=0.25,"lightY":0..1=0.2,"lightZ":0..2=0.6,"targetX":0..1=0.5,"targetY":0..1=0.55,"cone":1..89=45,"hotspot":0..100=50,"angle":-1…`
- `filter.render.pictureFrame` — Picture Frame… (Filter › Render)  
  `{"frame":"vineWithFlowers|vineWithLeaves|ivy|roses|daisies|berries|bamboo|waves|zigzag|dots|rope|scallops|doubleLine|snowflakes|stars|hearts","margin":0..30=4,"size":1..100=50,"arrangement":1..100=50,…`
- `filter.render.relight` — Relight… (Filter › Render)  
  `{"angle":-180..180=45,"elevation":0..90=40,"intensity":0..100=40,"ambient":0..100=55,"warmth":-100..100=0,"softness":1..100=25}`
- `filter.render.tree` — Tree… (Filter › Render)  
  `{"baseTreeType":1..34=1,"lightDirection":1..5=3,"leavesAmount":0..100=50,"leavesSize":0..200=100,"branchesHeight":50..300=100,"branchesThickness":50..200=100,"defaultLeaves":bool=true,"leavesColor":co…`
- `filter.sharpen.sharpen` — Sharpen (Filter › Sharpen)  
  `{}`
- `filter.sharpen.sharpenEdges` — Sharpen Edges (Filter › Sharpen)  
  `{}`
- `filter.sharpen.sharpenMore` — Sharpen More (Filter › Sharpen)  
  `{}`
- `filter.sharpen.smartSharpen` — Smart Sharpen… (Filter › Sharpen)  
  `{"amount":1..500=100,"radius":0.1..64=1,"reduceNoise":0..100=10}`
- `filter.sharpen.unsharpMask` — Unsharp Mask… (Filter › Sharpen)  
  `{"amount":1..500=50,"radius":0.1..1000=1,"threshold":0..255=0}`
- `filter.stylize.diffuse` — Diffuse… (Filter › Stylize)  
  `{"mode":"normal|darkenOnly|lightenOnly|anisotropic","seed":u32=0}`
- `filter.stylize.emboss` — Emboss… (Filter › Stylize)  
  `{"angle":-180..180=135,"height":1..100=3,"amount":1..500=100}`
- `filter.stylize.extrude` — Extrude… (Filter › Stylize)  
  `{"type":"blocks|pyramids","size":2..255=30,"depth":1..255=30,"depthMode":"random|levelBased","solidFrontFaces":bool,"maskIncompleteBlocks":bool,"seed":u32=0}`
- `filter.stylize.findEdges` — Find Edges (Filter › Stylize)  
  `{}`
- `filter.stylize.oilPaint` — Oil Paint… (Filter › Stylize)  
  `{"stylization":0.1..10=4,"cleanliness":0..10=5,"scale":0.1..10=1,"bristleDetail":0..10=5,"lighting":bool=true,"angle":-180..180=-60,"shine":0..10=1}`
- `filter.stylize.solarize` — Solarize (Filter › Stylize)  
  `{}`
- `filter.stylize.tiles` — Tiles… (Filter › Stylize)  
  `{"count":1..99=10,"maxOffset":1..99=10,"fill":"background|foreground|inverse|unaltered","seed":u32=0,"foreground":json,"background":json}`
- `filter.stylize.traceContour` — Trace Contour… (Filter › Stylize)  
  `{"level":0..255=128,"edge":"lower|upper"}`
- `filter.stylize.wind` — Wind… (Filter › Stylize)  
  `{"method":"wind|blast|stagger","direction":"fromRight|fromLeft","seed":u32=0}`
- `filter.vanishingPoint` — Vanishing Point… (Filter)  
  `{"planes":[{"corners":[[x,y]×4]} | {"from":plane,"edge":"top|right|bottom|left","angle":deg=90,"depth":1}],"focalLength":px=0,"paste":[{"plane":0,"layer":id? (else the clipboard),"at":[u,v]=[0.25,0.25…`
- `filter.video.deInterlace` — De-Interlace… (Filter › Video)  
  `{"eliminate":"oddFields|evenFields","createBy":"interpolation|duplication"}`
- `filter.video.ntscColors` — NTSC Colors (Filter › Video)  
  `{}`

## type (99)

- `type.antiAlias.crisp` — Crisp (Type › Anti-Alias)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.antiAlias.none` — None (Type › Anti-Alias)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.antiAlias.sharp` — Sharp (Type › Anti-Alias)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.antiAlias.smooth` — Smooth (Type › Anti-Alias)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.antiAlias.strong` — Strong (Type › Anti-Alias)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.antiAlias.windows` — Windows (Type › Anti-Alias)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.antiAlias.windowsLcd` — Windows LCD (Type › Anti-Alias)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.attachToPath` — Type on a Path  
  `{"layer":id? (default active Type layer),"shape":layerId? (a shape layer; default the work path),"subpath":index=0,"start":px=0 (offset along the path),"at":[x,y]? (instead of "start": begin where the…`
- `type.caret` — Type Caret  
  `{"layer":id?, "index":char (0..=length; empty text is 0)} → {"index","line","segment":[[x,y],[x,y]]} caret segment in document pixels, for rotated and vertical type too`
- `type.characterStyle.apply` — Apply Character Style  
  `{"id":u32|0|null (0/null: None / Basic Paragraph),"clearOverrides":bool=false (Alt-click),"layer":id? | "layers":[id]? (default: the selected type layers),"range":[startChar,endChar]? (one layer; defa…`
- `type.characterStyle.clearOverride` — Clear Override  
  `{"layer":id? | "layers":[id]? (default: the selected type layers),"range":[startChar,endChar]? (one layer; default all text)}`
- `type.characterStyle.delete` — Delete Style  
  `{"id":u32} (text keeps its formatting as overrides)`
- `type.characterStyle.duplicate` — Duplicate Style  
  `{"id":u32}`
- `type.characterStyle.list` — List Character Styles  
  `{"layer":id? | "layers":[id]? (default: the selected type layers),"range":[startChar,endChar]? (one layer; default all text)} → {"styles":[{"id","name",attributes,"resolved"}],"current":{"character":i…`
- `type.characterStyle.new` — New Character Style  
  `{"name":str?,"attrs":{model fields as in type.info ("size_pt":36,"font_family":"Inter","align":"Center",…) or Character/Paragraph panel keys as in type.setStyle ("size":36,"font":"Inter","color":"#rrg…`
- `type.characterStyle.redefine` — Redefine Character Style  
  `{"id":u32? (default: the targeted text's style),"layer":id? | "layers":[id]? (default: the selected type layers),"range":[startChar,endChar]? (one layer; default all text)} (the style takes the format…`
- `type.characterStyle.rename` — Rename Style  
  `{"id":u32,"name":str}`
- `type.characterStyle.set` — Character Style Options  
  `{"id":u32 (paragraph: 0 = Basic Paragraph),"name":str?,"attrs":{model fields as in type.info ("size_pt":36,"font_family":"Inter","align":"Center",…) or Character/Paragraph panel keys as in type.setSty…`
- `type.convertToParagraphText` — Convert to Paragraph Text (Type)  
  `{"layer":id?}`
- `type.convertToPointText` — Convert to Point Text (Type)  
  `{"layer":id?}`
- `type.convertToShape` — Convert to Shape (Type)  
  `{"layer":id?}`
- `type.create` — New Type Layer (Layer › New)  
  `{"x":px,"y":px (baseline anchor of point text),"text":str,"box":[x,y,w,h]? (paragraph text),"name":str?,"align":"left|center|right|justify…"?,"orientation":"horizontal|vertical"="horizontal", …charact…`
- `type.createSelection` — Type Mask  
  `{"layer":id|name? (a type layer whose glyphs become the selection),"removeLayer":bool=false (delete that layer in the same step: the Type Mask tools' temporary text),"operation":"new|add|subtract|inte…`
- `type.createWorkPath` — Create Work Path (Type)  
  `{"layer":id?}`
- `type.decreaseSize` — Decrease Type Size  
  `{"layer":id?,"range":[startChar,endChar]? (default all),"by":pt? (as the layer appears)}`
- `type.decreaseSizeMore` — Decrease Type Size by 10  
  `{"layer":id?,"range":[startChar,endChar]? (default all),"by":pt? (as the layer appears)}`
- `type.detachFromPath` — Release Type from Path  
  `{"layer":id?}`
- `type.edit` — Edit Type  
  `{"layer":id?,"text":str? (replace all, styles kept),"replace":{"start":char,"end":char,"text":str}?,"runs":[{"start":char,"end":char,…character keys}]?,"box":[x,y,w,h]? (to paragraph text),"point":[x,…`
- `type.fillPath` — Area Type  
  `{"layer":id? (default active Type layer),"shape":layerId? (a shape layer; default the work path)} → the text wraps inside the path's closed subpaths, holes included`
- `type.font.favorite` — Add to Favorites  
  `{"family":str,"on":bool?=toggle} → family, favorite, favorites`
- `type.font.library` — Font Library  
  `{} → favorites`
- `type.fonts` — List Fonts  
  `{"family":str? (faces of one family)}`
- `type.hitTest` — Hit-Test Type  
  `{"layer":id?, "x":px, "y":px} → {"layer","index":char,"line","inside":bool}. No layer: the topmost visible type layer whose laid-out text or rendered pixels contain the point (same order as the Type t…`
- `type.increaseSize` — Increase Type Size  
  `{"layer":id?,"range":[startChar,endChar]? (default all),"by":pt? (as the layer appears)}`
- `type.increaseSizeMore` — Increase Type Size by 10  
  `{"layer":id?,"range":[startChar,endChar]? (default all),"by":pt? (as the layer appears)}`
- `type.info` — Type Layer Info  
  `{"layer":id?} → text, runs/paragraphs (char offsets + styles), shape, transform, laid-out lines (text space px), bounds`
- `type.insertText` — Insert Glyph  
  `{"layer":id?,"text":str,"at":char? (default: end of text),"range":[startChar,endChar]? (replaced),"label":str?} → {"layer","caret"}`
- `type.loadDefaultTypeStyles` — Load Default Type Styles (Type)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.navigate` — Navigate Type  
  `{"layer":id?, "index":char, "move":"wordPrev|wordNext|linePrev|lineNext|lineStart|lineEnd|start|end", "x":px?} → {"index"}. Words are alphanumeric runs. x is the document x to keep across linePrev/lin…`
- `type.openType.contextualAlternates` — Contextual Alternates (Type › OpenType)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.discretionaryLigatures` — Discretionary Ligatures (Type › OpenType)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.fractions` — Fractions (Type › OpenType)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.numerals.default` — Default (Type › OpenType › Numerals)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.openType.numerals.lining` — Lining (Type › OpenType › Numerals)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.openType.numerals.oldstyle` — Oldstyle (Type › OpenType › Numerals)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.openType.numerals.proportional` — Proportional (Type › OpenType › Numerals)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.openType.numerals.proportionalLining` — Proportional Lining (Type › OpenType › Numerals)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.openType.numerals.proportionalOldstyle` — Proportional Oldstyle (Type › OpenType › Numerals)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.openType.numerals.tabular` — Tabular (Type › OpenType › Numerals)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.openType.numerals.tabularLining` — Tabular Lining (Type › OpenType › Numerals)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.openType.numerals.tabularOldstyle` — Tabular Oldstyle (Type › OpenType › Numerals)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.openType.oldstyle` — Oldstyle (Type › OpenType)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.ordinals` — Ordinals (Type › OpenType)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.ornaments` — Ornaments (Type › OpenType)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.standardLigatures` — Standard Ligatures (Type › OpenType)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticAlternates` — Stylistic Alternates (Type › OpenType)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set1` — Set 1 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set10` — Set 10 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set11` — Set 11 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set12` — Set 12 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set13` — Set 13 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set14` — Set 14 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set15` — Set 15 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set16` — Set 16 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set17` — Set 17 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set18` — Set 18 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set19` — Set 19 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set2` — Set 2 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set20` — Set 20 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set3` — Set 3 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set4` — Set 4 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set5` — Set 5 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set6` — Set 6 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set7` — Set 7 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set8` — Set 8 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.stylisticSets.set9` — Set 9 (Type › OpenType › Stylistic Sets)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.swash` — Swash (Type › OpenType)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.openType.titlingAlternates` — Titling Alternates (Type › OpenType)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"on":bool? (default: toggle representative),"range":[startChar,endChar]? (single layer; default all)}`
- `type.orientation.horizontal` — Horizontal (Type › Orientation)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.orientation.vertical` — Vertical (Type › Orientation)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers)}`
- `type.paragraphStyle.apply` — Apply Paragraph Style  
  `{"id":u32|0|null (0/null: None / Basic Paragraph),"clearOverrides":bool=false (Alt-click),"layer":id? | "layers":[id]? (default: the selected type layers),"range":[startChar,endChar]? (one layer; defa…`
- `type.paragraphStyle.clearOverride` — Clear Override  
  `{"layer":id? | "layers":[id]? (default: the selected type layers),"range":[startChar,endChar]? (one layer; default all text)}`
- `type.paragraphStyle.delete` — Delete Style  
  `{"id":u32} (text keeps its formatting as overrides)`
- `type.paragraphStyle.duplicate` — Duplicate Style  
  `{"id":u32}`
- `type.paragraphStyle.list` — List Paragraph Styles  
  `{"layer":id? | "layers":[id]? (default: the selected type layers),"range":[startChar,endChar]? (one layer; default all text)} → {"styles":[{"id","name",attributes,"resolved"}],"current":{"character":i…`
- `type.paragraphStyle.new` — New Paragraph Style  
  `{"name":str?,"attrs":{model fields as in type.info ("size_pt":36,"font_family":"Inter","align":"Center",…) or Character/Paragraph panel keys as in type.setStyle ("size":36,"font":"Inter","color":"#rrg…`
- `type.paragraphStyle.redefine` — Redefine Paragraph Style  
  `{"id":u32? (default: the targeted text's style),"layer":id? | "layers":[id]? (default: the selected type layers),"range":[startChar,endChar]? (one layer; default all text)} (the style takes the format…`
- `type.paragraphStyle.rename` — Rename Style  
  `{"id":u32,"name":str}`
- `type.paragraphStyle.set` — Paragraph Style Options  
  `{"id":u32 (paragraph: 0 = Basic Paragraph),"name":str?,"attrs":{model fields as in type.info ("size_pt":36,"font_family":"Inter","align":"Center",…) or Character/Paragraph panel keys as in type.setSty…`
- `type.pasteLoremIpsum` — Paste Lorem Ipsum (Type)  
  `{"layer":id?,"at":char? (default end),"new":bool=false (new paragraph text layer)}`
- `type.rasterize` — Rasterize Type (Layer › Rasterize)  
  `{"layer":id?}`
- `type.rasterizeTypeLayer` — Rasterize Type Layer (Type)  
  `{"layer":id?}`
- `type.replaceAllMissingFonts` — Replace All Missing Fonts (Type)  
  `{} (with the default family)`
- `type.resolveMissingFonts` — Resolve Missing Fonts… (Type)  
  `{"map":{"Missing Family":"Installed Family"}?} (no map: list the missing families)`
- `type.saveDefaultTypeStyles` — Save Default Type Styles (Type)  
  `{} (from the active type layer; new type layers start from them)`
- `type.setPathPlacement` — Set Path Placement  
  `{"layer":id? (default active Type layer),"start":finite f32 arc-length pixels?,"end":finite f32 arc-length pixels|null?,"flip":bool?}. Updates existing path text; omitted values are preserved. Offsets…`
- `type.setStyle` — Set Type Style  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"range":[startChar,endChar]? (single layer; default all),"metricsAsShown":bool=false (size/leading/leadingBy include each layer's transf…`
- `type.updateAllTextLayers` — Update All Text Layers (Type)  
  `{}`
- `type.warpText` — Warp Text… (Type)  
  `{"layer":id? or "layers":[id,…]? (default selected Type layers),"style":"none|arc|arcLower|arcUpper|arch|bulge|shellLower|shellUpper|flag|wave|fish|rise|fisheye|inflate|squeeze|twist"="arc","orientati…`

## edit (79)

- `edit.assignProfile` — Assign Profile… (Edit)  
  `{"profile":"working|srgb|display-p3|adobe-rgb-compat|prophoto-compat|linear-srgb|rec2020|gray-gamma-2.2|sgray|dot-gain-20-compat|lab-d50|coated-cmyk|none" (or a path to an .icc file)}`
- `edit.autoAlignLayers` — Auto-Align Layers… (Edit)  
  `{"projection":"auto|perspective|cylindrical|spherical|collage|reposition","reference":layer id?=the locked selected layer, else the bottom selected layer,"geometricCorrection":bool=false,"interpolatio…`
- `edit.autoBlendLayers` — Auto-Blend Layers… (Edit)  
  `{"method":"panorama|stack","seamlessTones":bool=true,"haloControl":0..8=2,"depthMap":bool=false}`
- `edit.checkSpelling` — Check Spelling… (Edit)  
  `{"action":"list|change|changeAll|addToDictionary|removeFromDictionary|suggest"="list","allLayers":bool=true,"layer":id|name? (check one layer),"ignore":[word]? (Ignore All for this check),"suggestions…`
- `edit.clear` — Clear (Edit)  
  `{"target":"mask"|{"color":i}|{"colors":[i,…]}?=Channels panel target,"layer":id|name?=active} (a targeted mask, channel or Quick Mask is cleared alone)`
- `edit.colorSettings` — Color Settings… (Edit)  
  `{"workingRgb":"srgb|display-p3|adobe-rgb-compat|prophoto-compat|linear-srgb|rec2020","workingCmyk":"coated-cmyk","workingGray":"dot-gain-20-compat|sgray|gray-gamma-2.2","policyRgb":"preserve|convert|o…`
- `edit.contentAwareFill` — Content-Aware Fill… (Edit)  
  `{"sampling":"auto|rectangular|custom","margin":px?,"area":[x,y,w,h]?,"channel":index|name?,"samplingStrokes":[{"mode":"add|subtract","size":px,"points":[[x,y],…]}]? (the workspace's Sampling Brush, af…`
- `edit.contentAwareScale` — Content-Aware Scale (Edit)  
  `{"width":px?,"height":px?,"scaleX":1..400=100,"scaleY":1..400=100,"x":px?,"y":px?,"amount":0..100=100,"protect":"none"|channel index|name,"protectSkinTones":bool=false}`
- `edit.convertToProfile` — Convert to Profile… (Edit)  
  `{"profile":"srgb|display-p3|adobe-rgb-compat|prophoto-compat|linear-srgb|rec2020|gray-gamma-2.2|sgray|lab-d50|coated-cmyk|working" (or a path to an .icc file),"intent":"perceptual|relative|saturation|…`
- `edit.copy` — Copy (Edit)  
  `{"target":"mask|filterMask"|{"color":i}|{"colors":[i,…]}?=Channels panel target,"layer":id|name?=active (colour targets only)} (a targeted mask, colour or alpha channel copies that channel as grayscal…`
- `edit.copyMerged` — Copy Merged (Edit)  
  `{}`
- `edit.cut` — Cut (Edit)  
  `{"target":"mask|filterMask"|{"color":i}|{"colors":[i,…]}?=Channels panel target,"layer":id|name?=active (colour targets only)} (a targeted mask or colour channel cuts that channel only; a colour set c…`
- `edit.defineBrushPreset` — Define Brush Preset… (Edit)  
  `{"name":text}`
- `edit.defineCustomShape` — Define Custom Shape… (Edit)  
  `{"name":text,"path":"work|<saved path name>"?}`
- `edit.definePattern` — Define Pattern… (Edit)  
  `{"name":text,"rect":[x0,y0,x1,y1]?} → {"pattern":id} (name: default the document's name numbered past the library's names; rect: default the selection bounds or else the canvas; added to the library f…`
- `edit.deleteAndFillSelection` — Delete and Fill Selection  
  `{}`
- `edit.fade` — Fade… (Edit)  
  `{"opacity":0..100=100,"mode":"normal|multiply|screen|overlay|softLight|hardLight|darken|lighten|difference|color|luminosity"}`
- `edit.fill` — Fill… (Edit)  
  `{"contents":"foreground|background|color|contentAware|pattern|history|black|gray|white"="color","color":"#rrggbb|[r,g,b,a]"=foreground (contents=color),"pattern":id|name (contents=pattern),"scale":%=1…`
- `edit.fillBackground` — Fill with Background Color  
  `{"layer":id|name?,"target":"pixels"|"mask"|"filterMask"|"quickMask"|{"channel":i}?}`
- `edit.fillBackgroundPreserve` — Fill with Background Color, Preserve Transparency  
  `{"layer":id|name?,"target":"pixels"|"mask"|"filterMask"|"quickMask"|{"channel":i}?}`
- `edit.fillForeground` — Fill with Foreground Color  
  `{"layer":id|name?,"target":"pixels"|"mask"|"filterMask"|"quickMask"|{"channel":i}?}`
- `edit.fillForegroundPreserve` — Fill with Foreground Color, Preserve Transparency  
  `{"layer":id|name?,"target":"pixels"|"mask"|"filterMask"|"quickMask"|{"channel":i}?}`
- `edit.fillHistory` — Fill from History  
  `{"state":n? (default: the History Brush's source, the oldest state still held),"layer":id?,"target":"pixels"|"mask"|"quickMask"|{"channel":i}?,"preserveTransparency":bool?}`
- `edit.findAndReplaceText` — Find and Replace Text… (Edit)  
  `{"find":text,"replace":text,"action":"changeAll|find|change|changeFind","caseSensitive":bool=false,"wholeWord":bool=false,"forward":bool=true,"allLayers":bool=true}`
- `edit.installedProfiles` — Installed Profiles  
  `{"class":"any|input|display|output|deviceLink|colorSpace|abstract|namedColor"="any","colorSpace":"any|rgb|cmyk|gray"="any"} → {profiles: [{path, description, class, colorSpace}], dirs} (the OS profile…`
- `edit.keyboardShortcuts` — Keyboard Shortcuts… (Edit)  
  `{"set":{"<command id>|tools.temporary.hand|zoomIn|zoomOut":"Cmd+Shift+X"|""(remove)|null(default)}?,"alternates":{"<command id>":["F3",…]|[](none)|null(default)}?,"reset":true|["<id>",…]?,"removeConfl…`
- `edit.menus` — Menus… (Edit)  
  `{"hide":["<id>",…]?,"show":["<id>",…]?,"color":{"<id>":"red|orange|yellow|green|blue|violet|gray|none"}?,"reset":bool=false}`
- `edit.paste` — Paste (Edit)  
  `{"as":"pixels|path|shape"? (explicit mode: active layered document/composite only; SVG canvas is centred, Path/Shape require retained vector source),"center":[x,y]? (finite explicit coordinates within…`
- `edit.pasteSpecial.pasteInPlace` — Paste in Place (Edit › Paste Special)  
  `{"target":"pixels"|"mask"|"quickMask"|{"channel":i}=Channels panel target (not pixels: the luminosity pasted into that mask or channel)}`
- `edit.pasteSpecial.pasteInto` — Paste Into (Edit › Paste Special)  
  `{"center":[x,y]?,"target":"pixels"|"mask"|"quickMask"|{"channel":i}=Channels panel target (not pixels: the luminosity pasted into that mask or channel)}`
- `edit.pasteSpecial.pasteOutside` — Paste Outside (Edit › Paste Special)  
  `{"center":[x,y]?,"target":"pixels"|"mask"|"quickMask"|{"channel":i}=Channels panel target (not pixels: the luminosity pasted into that mask or channel)}`
- `edit.perspectiveWarp` — Perspective Warp (Edit)  
  `{"planes":[{"src":[[x,y]×4],"dst":[[x,y]×4]}…] (corners clockwise from top-left; corners that coincide in src are linked),"straighten":"horizontal|vertical|auto"?,"interpolation":"bicubic|bilinear|nea…`
- `edit.preferences.cursors` — Cursors… (Edit › Preferences)  
  `{}`
- `edit.preferences.enhancedControls` — Enhanced Controls… (Edit › Preferences)  
  `{}`
- `edit.preferences.export` — Export… (Edit › Preferences)  
  `{}`
- `edit.preferences.fileHandling` — File Handling… (Edit › Preferences)  
  `{}`
- `edit.preferences.general` — General… (Edit › Preferences)  
  `{}`
- `edit.preferences.guidesGridAndSlices` — Guides, Grid & Slices… (Edit › Preferences)  
  `{}`
- `edit.preferences.historyLog` — History Log… (Edit › Preferences)  
  `{}`
- `edit.preferences.integrations` — Integrations… (Edit › Preferences)  
  `{}`
- `edit.preferences.interface` — Interface… (Edit › Preferences)  
  `{}`
- `edit.preferences.performance` — Performance… (Edit › Preferences)  
  `{}`
- `edit.preferences.plugIns` — Plugins… (Edit › Preferences)  
  `{}`
- `edit.preferences.rawDefaults` — RAW Defaults… (Edit › Preferences)  
  `{}`
- `edit.preferences.scratchDisks` — Scratch Disks… (Edit › Preferences)  
  `{}`
- `edit.preferences.tools` — Tools… (Edit › Preferences)  
  `{}`
- `edit.preferences.transparencyAndGamut` — Transparency & Gamut… (Edit › Preferences)  
  `{}`
- `edit.preferences.type` — Type… (Edit › Preferences)  
  `{}`
- `edit.preferences.unitsAndRulers` — Units & Rulers… (Edit › Preferences)  
  `{}`
- `edit.preferences.workspace` — Workspace… (Edit › Preferences)  
  `{}`
- `edit.presets.exportImportPresets` — Export/Import Presets… (Edit › Presets)  
  `{"action":"export|import","kinds":["brushes","customShapes","tools"]?,"data":json (import),"includeBuiltins":bool=false}`
- `edit.presets.migratePresets` — Migrate Presets (Edit › Presets)  
  `{path} → {migrated, added:{gradients,styles,shapes,patternGroups,toolPresets}}: merge a presets/preferences file into the library (appends groups by name)`
- `edit.presets.presetManager` — Preset Manager… (Edit › Presets)  
  `{"action":"list|rename|delete|move","kind":"brushes|customShapes|patterns","index":n?,"name":str?,"newName":str?,"to":n?}`
- `edit.profileInfo` — Profile Info  
  `{"profile":"<builtin id>|document|/path/to/profile.icc"=document}`
- `edit.puppetWarp` — Puppet Warp (Edit)  
  `{"pins":[{"src":[x,y],"dst":[x,y],"rotate":deg?,"depth":n?}…],"mode":"rigid|normal|distort"="normal","density":"fewer|normal|more"="normal","expansion":px=2,"interpolation":"bicubic|bilinear|nearest",…`
- `edit.purge.all` — All (Edit › Purge)  
  `{}`
- `edit.purge.clipboard` — Clipboard (Edit › Purge)  
  `{}`
- `edit.purge.histories` — Histories (Edit › Purge)  
  `{}`
- `edit.purge.undo` — Undo (Edit › Purge)  
  `{}`
- `edit.purge.videoCache` — Video Cache (Edit › Purge)  
  `{}`
- `edit.redo` — Redo (Edit)  
  `{}`
- `edit.stroke` — Stroke… (Edit)  
  `{"width":1..250=1,"color":"#rrggbb|[r,g,b,a]"=foreground,"location":"inside|center|outside"="center","mode":"any layer blend mode"="normal","opacity":0..100=100,"preserveTransparency":bool=false}`
- `edit.toggleLastState` — Toggle Last State (Edit)  
  `{}`
- `edit.toolbar` — Toolbar… (Edit)  
  `{"hidden":["<tool>",…]?,"order":["<tool>",…]?,"reset":bool=false}`
- `edit.transform` — Free Transform  
  `{"layer":id?,"layers":[id,…]? (several layers moved by one box, one step; default with neither = the selected layers, as Photoshop's Free Transform with several selected; refused as locked when the Ba…`
- `edit.transform.again` — Again (Edit › Transform)  
  `{}`
- `edit.transform.againCopy` — Transform Again on a Copy  
  `{} (duplicates the active layer and repeats the last transform on the copy: step and repeat)`
- `edit.transform.flipHorizontal` — Flip Horizontal (Edit › Transform)  
  `{"target":"pixels"|"mask"|"vectorMask"|"quickMask"|{"channel":i}=Channels panel target (an unlinked mask, a vector mask, an alpha channel or the Quick Mask turns alone)}`
- `edit.transform.flipVertical` — Flip Vertical (Edit › Transform)  
  `{"target":"pixels"|"mask"|"vectorMask"|"quickMask"|{"channel":i}=Channels panel target (an unlinked mask, a vector mask, an alpha channel or the Quick Mask turns alone)}`
- `edit.transform.removeWarpSplit` — Remove Warp Split (Edit › Transform)  
  `{"warp":{…}? (the warp being edited; returned split),"rect":[x0,y0,x1,y1]?,"at":[x,y]? (document point; default = middle of the patch)} — without `warp`, edits the active smart object's warp. A 1×1 cu…`
- `edit.transform.rotate180` — Rotate 180° (Edit › Transform)  
  `{"target":"pixels"|"mask"|"vectorMask"|"quickMask"|{"channel":i}=Channels panel target (an unlinked mask, a vector mask, an alpha channel or the Quick Mask turns alone)}`
- `edit.transform.rotate90Ccw` — Rotate 90° Counter Clockwise (Edit › Transform)  
  `{"target":"pixels"|"mask"|"vectorMask"|"quickMask"|{"channel":i}=Channels panel target (an unlinked mask, a vector mask, an alpha channel or the Quick Mask turns alone)}`
- `edit.transform.rotate90Cw` — Rotate 90° Clockwise (Edit › Transform)  
  `{"target":"pixels"|"mask"|"vectorMask"|"quickMask"|{"channel":i}=Channels panel target (an unlinked mask, a vector mask, an alpha channel or the Quick Mask turns alone)}`
- `edit.transform.splitWarpCrosswise` — Split Warp Crosswise (Edit › Transform)  
  `{"warp":{…}? (the warp being edited; returned split),"rect":[x0,y0,x1,y1]?,"at":[x,y]? (document point; default = middle of the patch)} — without `warp`, edits the active smart object's warp. A 1×1 cu…`
- `edit.transform.splitWarpHorizontally` — Split Warp Horizontally (Edit › Transform)  
  `{"warp":{…}? (the warp being edited; returned split),"rect":[x0,y0,x1,y1]?,"at":[x,y]? (document point; default = middle of the patch)} — without `warp`, edits the active smart object's warp. A 1×1 cu…`
- `edit.transform.splitWarpVertically` — Split Warp Vertically (Edit › Transform)  
  `{"warp":{…}? (the warp being edited; returned split),"rect":[x0,y0,x1,y1]?,"at":[x,y]? (document point; default = middle of the patch)} — without `warp`, edits the active smart object's warp. A 1×1 cu…`
- `edit.transform.warp` — Warp (Edit › Transform)  
  `{"layer":id?,"rect":[x0,y0,x1,y1]? (warp box; default = layer content ∩ selection),"style":"custom|none|arc|arcLower|arcUpper|arch|bulge|shellLower|shellUpper|flag|wave|fish|rise|fisheye|inflate|squee…`
- `edit.transform.warpGrid` — Warp Grid  
  `{"warp":{…}? (the warp being edited; returned with the new mesh),"rect":[x0,y0,x1,y1]?,"size":n|"default"|"3"|"4"|"5" (square patches, 1..=64; 1 and "default" are the single-patch grid)} — without `wa…`
- `edit.undo` — Undo (Edit)  
  `{}`

## image (66)

- `image.adjustments.blackWhite` — Black & White… (Image › Adjustments)  
  `{"reds":-200..300=40,"yellows":-200..300=60,"greens":-200..300=40,"cyans":-200..300=60,"blues":-200..300=20,"magentas":-200..300=80,"tint":bool=false,"tintColor":"#rrggbb"}`
- `image.adjustments.brightnessContrast` — Brightness/Contrast… (Image › Adjustments)  
  `{"brightness":-150..150=0,"contrast":-50..100=0,"legacy":bool=false}`
- `image.adjustments.channelMixer` — Channel Mixer… (Image › Adjustments)  
  `{"red":json,"green":json,"blue":json,"gray":json,"monochrome":bool=false} (per output channel [red %, green %, blue %, constant %] in -200..200; gray = the monochrome mix)`
- `image.adjustments.colorBalance` — Color Balance… (Image › Adjustments)  
  `{"shadows":json,"midtones":json,"highlights":json,"preserveLuminosity":bool=true} (each tone [cyan-red, magenta-green, yellow-blue] in -100..100)`
- `image.adjustments.colorLookup` — Color Lookup… (Image › Adjustments)  
  `{"lut":"none|warm|cool|tealOrange|bleachBypass|fadedFilm|dayForNight|monoContrast|crossProcess"="none","file":text,"interpolation":"trilinear|tetrahedral"="trilinear","dither":bool=false,"data":text,"…`
- `image.adjustments.colorLookup.list` — List Color Lookup Looks  
  `{}`
- `image.adjustments.curves` — Curves… (Image › Adjustments)  
  `{"points":json,"red":json,"green":json,"blue":json,"pencil":bool=false,"smooth":0..10=0,"eyedropper":json} (curves as [[in,out],…] in 0..255, 2..19 points: points = composite; red/green/blue, gray, cy…`
- `image.adjustments.desaturate` — Desaturate (Image › Adjustments)  
  `{"target":"pixels"|"mask"|{"color":i}|{"colors":[i,…]}?=Channels panel target,"layer":id|name?=active}`
- `image.adjustments.equalize` — Equalize (Image › Adjustments)  
  `{"selectedAreaOnly":bool=true (with a selection, false equalizes the layer within the canvas by the selection's histogram)}`
- `image.adjustments.exposure` — Exposure… (Image › Adjustments)  
  `{"exposure":-20..20=0,"offset":-0.5..0.5=0,"gamma":0.01..9.99=1}`
- `image.adjustments.gradientMap` — Gradient Map… (Image › Adjustments)  
  `{"stops":json,"reverse":bool=false,"dither":bool=false} (stops [[location 0..1, "#rrggbb"], …], 2..64)`
- `image.adjustments.hdrToning` — HDR Toning… (Image › Adjustments)  
  `{"radius":1..500=30,"strength":0.1..4=0.5,"gamma":0.1..2=1,"exposure":-5..5=0,"detail":-100..300=30,"shadow":-100..100=0,"highlight":-100..100=0,"vibrance":-100..100=0,"saturation":-100..100=20,"curve…`
- `image.adjustments.hueSaturation` — Hue/Saturation… (Image › Adjustments)  
  `{"hue":-180..180=0,"saturation":-100..100=0,"lightness":-100..100=0,"colorize":bool=false,"reds":json,"yellows":json,"greens":json,"cyans":json,"blues":json,"magentas":json} (per range {"hue","saturat…`
- `image.adjustments.invert` — Invert (Image › Adjustments)  
  `{}`
- `image.adjustments.levels` — Levels… (Image › Adjustments)  
  `{"inBlack":0..253=0,"gamma":0.01..9.99=1,"inWhite":2..255=255,"outBlack":0..255=0,"outWhite":0..255=255,"red":json,"green":json,"blue":json,"eyedropper":json} (top level = composite; per channel {"inB…`
- `image.adjustments.matchColor` — Match Color… (Image › Adjustments)  
  `{"source":doc,"sourceLayer":json,"luminance":1..200=100,"intensity":1..200=100,"fade":0..100=0,"neutralize":bool=false,"useSelectionInSource":bool=false,"useSelectionInTarget":bool=false} (source: doc…`
- `image.adjustments.photoFilter` — Photo Filter… (Image › Adjustments)  
  `{"filter":"warming85|warmingLBA|warming81|cooling80|coolingLBB|cooling82|red|orange|yellow|green|cyan|blue|violet|magenta|sepia|deepRed|deepBlue|deepEmerald|deepYellow|underwater","color":"#rrggbb","d…`
- `image.adjustments.posterize` — Posterize… (Image › Adjustments)  
  `{"levels":2..255=4}`
- `image.adjustments.replaceColor` — Replace Color… (Image › Adjustments)  
  `{"localized":bool=false,"color":color,"fuzziness":0..200=40,"range":0..100=100,"hue":-180..180=0,"saturation":-100..100=0,"lightness":-100..100=0,"points":[[x,y],…]?,"subtractPoints":[[x,y],…]?,"order…`
- `image.adjustments.selectiveColor` — Selective Color… (Image › Adjustments)  
  `{"method":"relative|absolute"="relative","colors":"reds|yellows|greens|cyans|blues|magentas|whites|neutrals|blacks"="reds","cyan":-100..100=0,"magenta":-100..100=0,"yellow":-100..100=0,"black":-100..1…`
- `image.adjustments.shadowsHighlights` — Shadows/Highlights… (Image › Adjustments)  
  `{"shadowAmount":0..100=35,"shadowTone":0..100=50,"shadowRadius":0..2500=30,"highlightAmount":0..100=0,"highlightTone":0..100=50,"highlightRadius":0..2500=30,"color":-100..100=20,"midtone":-100..100=0,…`
- `image.adjustments.threshold` — Threshold… (Image › Adjustments)  
  `{"level":1..255=128}`
- `image.adjustments.vibrance` — Vibrance… (Image › Adjustments)  
  `{"vibrance":-100..100=0,"saturation":-100..100=0}`
- `image.analysis.countTool` — Count Tool (Image › Analysis)  
  `{} → count groups and markers (edit with count.*)`
- `image.analysis.info` — Analysis Info  
  `{} → scale, ruler readout, count groups, note and log counts`
- `image.analysis.placeScaleMarker` — Place Scale Marker… (Image › Analysis)  
  `{"length":logical units=nice ≈ width/5,"font":str?,"fontSize":pt=12,"displayText":bool=true,"textPosition":"top|bottom"="bottom","color":"black|white"="black"}`
- `image.analysis.recordMeasurements` — Record Measurements (Image › Analysis)  
  `{"source":"auto|selection|ruler|count"="auto"} → appended Measurement Log rows (selection: summary + one row per feature)`
- `image.analysis.rulerTool` — Ruler Tool (Image › Analysis)  
  `{"start":[x,y],"end":[x,y],"protractor":[x,y]|null?,"clear":bool=false} (no params: read) → X/Y/W/H/angle/L1/L2`
- `image.analysis.selectDataPoints` — Select Data Points… (Image › Analysis)  
  `{"selection":[keys]|{key:bool}?,"ruler":[keys]|{key:bool}?,"count":[keys]|{key:bool}?,"reset":bool=false} (keys: label,dateTime,document,source,scale,scaleUnits,scaleFactor,count,area,perimeter,circul…`
- `image.analysis.setMeasurementScale` — Set Measurement Scale… (Image › Analysis)  
  `{"preset":"default|custom"="custom","pixelLength":px,"logicalLength":number,"units":str (e.g. "mm")} (no params: read the scale)`
- `image.analysis.straightenLayer` — Straighten Layer  
  `{"crop":bool=(active layer is the Background)} (rotates so the ruler line is level; crop = rotate the canvas and crop to the image; off for the Background, two or more selected layers, a group, Lock A…`
- `image.applyDataSet` — Apply Data Set… (Image)  
  `{name|index} → {applied, index}: sets layer visibility/text/pixels from the data set (one history step)`
- `image.applyImage` — Apply Image… (Image)  
  `{"source":{"document":index?,"layer":id|name|{"name":str}|{"background":true}|"merged"="merged","channel":"composite"|"red|…"|index|"selection"|"transparency"|"mask"="composite","invert":bool=false},"…`
- `image.autoColor` — Auto Color (Image)  
  `{}`
- `image.autoContrast` — Auto Contrast (Image)  
  `{}`
- `image.autoTone` — Auto Tone (Image)  
  `{}`
- `image.calculations` — Calculations… (Image)  
  `{"source1":{"document","layer","channel","invert"},"source2":{…},"blending":"multiply|…"="multiply","opacity":0..100=100,"scale":1..2=1,"offset":-255..255=0,"mask":{…}?,"result":"newChannel|newDocumen…`
- `image.canvasSize` — Canvas Size… (Image)  
  `{"width":number,"height":number,"units":"px|percent"="px" (percent uses each current side; absolute sizes only),"relative":bool=false,"anchor":"topLeft|top|topRight|left|center|right|bottomLeft|bottom…`
- `image.crop` — Crop (Image)  
  `{"x":px,"y":px,"width":px,"height":px,"angle":-3600..3600=0,"deleteCroppedPixels":bool=true,"contentAware":bool=false,"targetWidth":px,"targetHeight":px,"resolution":ppi,"resample":"bicubic|bilinear|n…`
- `image.detectFaces` — Detect Faces  
  `{"minScore":0..1=0.5,"sampleAllLayers":bool=true} → {"faces":[{"score","rect":[x,y,w,h],"landmarks":{"rightEye","leftEye","nose","mouthRight","mouthLeft"}: [x,y] each},…]} (best first; "rightEye" is t…`
- `image.duplicate` — Duplicate… (Image)  
  `{"name":str,"mergedOnly":bool=false}`
- `image.imageRotation.180` — 180° (Image › Image Rotation)  
  `{}`
- `image.imageRotation.90ccw` — 90° Counter Clockwise (Image › Image Rotation)  
  `{}`
- `image.imageRotation.90cw` — 90° Clockwise (Image › Image Rotation)  
  `{}`
- `image.imageRotation.flipCanvasHorizontal` — Flip Canvas Horizontal (Image › Image Rotation)  
  `{}`
- `image.imageRotation.flipCanvasVertical` — Flip Canvas Vertical (Image › Image Rotation)  
  `{}`
- `image.imageSize` — Image Size… (Image)  
  `{"width":number,"height":number,"units":"px|pt"="px" (points use the document's current resolution),"percent":%? (both sides; an explicit side wins),"resolution":ppi,"keepPrintSize":bool=false (with o…`
- `image.mode.bitmap` — Bitmap… (Image › Mode)  
  `{"resolution":1..30000=document,"method":"diffusion|threshold|pattern|halftone|customPattern"="diffusion","frequency":1..999=53,"angle":-180..180=45,"shape":"round|ellipse|line|square|diamond|cross"="…`
- `image.mode.bits16` — 16 Bits/Channel (Image › Mode)  
  `{}`
- `image.mode.bits32` — 32 Bits/Channel (Image › Mode)  
  `{}`
- `image.mode.bits8` — 8 Bits/Channel (Image › Mode)  
  `{}`
- `image.mode.cmyk` — CMYK Color (Image › Mode)  
  `{"profile":"<builtin id>|working|/path/to/profile.icc"=working,"intent":"perceptual|relative|saturation|absolute"="relative","bpc":bool=true}`
- `image.mode.colorTable` — Color Table… (Image › Mode)  
  `{"table":"custom|blackBody|grayscale|spectrum|systemMac|systemWindows|web"="custom","colors":json,"entries":json,"transparent":json} (colors: ["#rrggbb", …]; entries: {"index": "#rrggbb"}; transparent…`
- `image.mode.duotone` — Duotone… (Image › Mode)  
  `{"type":"duotone|monotone|tritone|quadtone"="duotone","inks":json} (inks: [{"name","color":"#rrggbb","curve":[[in,out],…] in 0..100}, …])`
- `image.mode.grayscale` — Grayscale (Image › Mode)  
  `{"profile":"<builtin id>|working|/path/to/profile.icc"=working,"intent":"perceptual|relative|saturation|absolute"="relative","bpc":bool=true}`
- `image.mode.indexedColor` — Indexed Color… (Image › Mode)  
  `{"palette":"selective|perceptual|adaptive|exact|systemMac|systemWindows|web|uniform"="selective","colors":2..256=256,"forced":"blackWhite|none|primaries|web"="blackWhite","transparency":bool=true,"mat…`
- `image.mode.lab` — Lab Color (Image › Mode)  
  `{"profile":"<builtin id>|working|/path/to/profile.icc"=working,"intent":"perceptual|relative|saturation|absolute"="relative","bpc":bool=true}`
- `image.mode.multichannel` — Multichannel (Image › Mode)  
  `{} (flattens; RGB → Cyan/Magenta/Yellow, CMYK → Cyan/Magenta/Yellow/Black, Lab → Alpha 1–3, Grayscale → Black, Duotone → its inks)`
- `image.mode.rgb` — RGB Color (Image › Mode)  
  `{"profile":"<builtin id>|working|/path/to/profile.icc"=working (Indexed→RGB preserves the document profile unless explicit),"intent":"perceptual|relative|saturation|absolute"="relative","bpc":bool=tru…`
- `image.perspectiveCrop` — Perspective Crop  
  `{"corners":[[x,y],[x,y],[x,y],[x,y]] (top-left, top-right, bottom-right, bottom-left; a convex quad, document px),"width":px,"height":px,"resolution":ppi,"interpolation":"bicubic|bilinear|nearest"="bi…`
- `image.revealAll` — Reveal All (Image)  
  `{}`
- `image.rotation.arbitrary` — Arbitrary… (Image › Image Rotation)  
  `{"angle":-359.99..359.99=0,"direction":"cw|ccw"="cw","interpolation":"bicubic|bilinear|nearest"="bicubic"}`
- `image.trap` — Trap… (Image)  
  `{width:px>=1=1} → {trapped,width}: spread inks at colour edges (CMYK only)`
- `image.trim` — Trim… (Image)  
  `{"basedOn":"transparent|topLeft|bottomRight"="transparent","top":bool=true,"bottom":bool=true,"left":bool=true,"right":bool=true}`
- `image.variables.dataSets` — Data Sets… (Image › Variables)  
  `{dataSets:[{name, values:[{variable, kind:visibility|text|pixels, value}]}], append?} → {defs,dataSets,active}`
- `image.variables.define` — Define… (Image › Variables)  
  `{defs:[{name, layer:id, type:visibility|textReplacement|pixelReplacement, method?:fit|fill|asIs|conform, align?, clip?}]} → {defs,dataSets,active}`

## file (60)

- `file.approveMemory` ⛔ — Approve High Memory PSD Import  
  `{"id":u64,"approve":bool=true,"background":bool=true}`
- `file.automate.batch` ⛔ — Batch… (File › Automate)  
  `{"action":name|index|[steps]? (used only when steps is absent; named actions exclude disabled steps),"set":str? (for a named action),"steps":[[commandId,params]|{"command":id,"params":{}}…] (a recorde…`
- `file.automate.conditionalModeChange` ⛔ — Conditional Mode Change… (File › Automate)  
  `{"from":["rgb","grayscale","cmyk","lab","indexed","bitmap",…]|"any"="any","to":"rgb|grayscale|cmyk|lab"}`
- `file.automate.contactSheetII` ⛔ — Contact Sheet II… (File › Automate)  
  `{"input":folder|[paths],"units":"inches|cm|mm|pixels"="inches","width":8,"height":10,"resolution":ppi=300,"mode":"rgb|gray|cmyk|lab"="rgb","depth":8|16=8,"columns":5,"rows":6,"placeAcrossFirst":bool=t…`
- `file.automate.createDroplet` ⛔ — Create Droplet… (File › Automate)  
  `{"path":str (.pcdroplet),"steps":[[id,params]…]?,"action":name|index|[steps]? (used only when steps is absent; named actions exclude disabled steps),"set":str? (with a named action: that set's action …`
- `file.automate.cropAndStraightenPhotos` ⛔ — Crop and Straighten Photos (File › Automate)  
  `{} → one new document per photo found on the scan (inside the selection when there is one)`
- `file.automate.fitImage` ⛔ — Fit Image… (File › Automate)  
  `{"width":px,"height":px,"dontEnlarge":bool=false,"resample":"automatic|preserveDetails|bicubicSmoother|bicubicSharper|bicubicAutomatic|bicubic|nearest|bilinear|lanczos"="bicubic"}`
- `file.automate.lensCorrection` ⛔ — Lens Correction… (File › Automate)  
  `{"input":folder|[files],"output":folder,"format":"same|jpg|png|tif|psd","quality":0..12?, …Filter › Lens Correction params ("profile" defaults to "auto")}`
- `file.automate.mergeToHdrPro` ⛔ — Merge to HDR Pro… (File › Automate)  
  `{"paths":[str]|folder,"useOpenDocuments":bool=false,"exposures":[ev]? (default EXIF, else estimated),"align":bool=true,"removeGhosts":bool=false,"ghostBase":int?,"mode":"32|16|8","method":"localAdapta…`
- `file.automate.photomerge` ⛔ — Photomerge… (File › Automate)  
  `{"paths":[str]|folder,"useOpenDocuments":bool=false,"layout":"auto|perspective|cylindrical|spherical|collage|reposition","blend":bool=true,"vignetteRemoval":bool=false,"geometricCorrection":bool=false…`
- `file.automate.runDroplet` ⛔ — Run Droplet  
  `{"droplet":path,"input":[files or folders],"output":folder? (default: droplet's, else <input folder>/droplet-output)} → {files, errors} (an input whose output name was already written in the run goes …`
- `file.close` — Close (File)  
  `{"document":index?,"save":"discard|ask"|false="discard"} (false means discard; ask refuses to close a changed document in headless playback)`
- `file.closeAll` — Close All (File)  
  `{}`
- `file.closeOthers` — Close Others (File)  
  `{"document":index? (the one to keep; default active)}`
- `file.export.artboardsToFiles` ⛔ — Artboards to Files… (File › Export)  
  `{"dir":folder,"format":"png|jpg|psd|tiff|…"="png","prefix":str=document name ("" = none),"artboards":[id]? (default all),"quality":0..12?} → {files}`
- `file.export.artboardsToPdf` ⛔ — Artboards to PDF… (File › Export)  
  `{"path":str (.pdf),"artboards":[id]?,"quality":0..12=10} → {path, pages} (one raster page per board)`
- `file.export.colorLookupTables` ⛔ — Color Lookup Tables… (File › Export)  
  `{"path":str? (.cube; omit to return the text),"size":2..129=33,"title":str?,"scope":"all|selected"="all","layers":[id,…]?} (selected layer IDs use original document stacking; masks are spatial and omi…`
- `file.export.dataSetsAsFiles` ⛔ — Data Sets as Files… (File › Export)  
  `{dir, format?:png, dataSets?[names], naming?:"{name}|{index}|{document}"} → {files,count}: apply each data set and export the flattened document; colliding filenames are rejected before writing (inclu…`
- `file.export.exportPreferences` ⛔ — Export Preferences… (File › Export)  
  `{"quickExportFormat":"png|jpg|gif|webp|exr"?,"quickExportLocation":"ask|sameFolder"?,"jpegQuality":1..100?,"webpLossless":bool?,"webpQuality":1..100?,"metadata":"none|copyright|all"?,"convertToSrgb":b…`
- `file.export.layerCompsToFiles` ⛔ — Layer Comps to Files… (File › Export)  
  `{"dir":folder,"format":"png|jpg|psd|tiff|…"="png","prefix":str=document name,"selectedOnly":bool=false (only the last applied comp),"comps":[id]?,"quality":0..12?} → {files}`
- `file.export.layersToFiles` ⛔ — Layers to Files… (File › Export)  
  `{"dir":folder,"format":"png|jpg|psd|tiff|…"="png","prefix":str=document name,"visibleOnly":bool=true,"trim":bool=false,"quality":0..12?,"jpegFormat":"baseline|optimized|progressive"?,"tiffLayers":bool…`
- `file.export.pathsToIllustrator` ⛔ — Paths to Illustrator… (File › Export)  
  `{"path":str? (.ai; omit to return the text),"paths":"all|work|<path name>"="all"} → {path, paths}`
- `file.export.presets.delete` ⛔ — Delete Export Preset  
  `{"name":str}`
- `file.export.presets.get` ⛔ — Get Export Preset  
  `{"name":str} -> {preset} (settings for Export As; nothing is exported)`
- `file.export.presets.list` ⛔ — List Export Presets  
  `{}`
- `file.export.presets.save` ⛔ — Save Export Preset  
  `{"name":str,"settings":{"format":"png|jpg|webp|tif|tga|ico","quality":1..100,"lossless":bool,"transparency":bool,"scale":1..1000,"width":px,"height":px,"lockAspect":bool,"sizing":"scale|pixels","metad…`
- `file.export.quickExport` ⛔ — Quick Export  
  `{"path":str? (required unless Export Preferences › Location is "sameFolder" and the document is saved)} → {path, format, bytes, warnings}`
- `file.export.renderVideo` ⛔ — Render Video… (File › Export)  
  `{} → {}`
- `file.export.saveForWebLegacy` ⛔ — Save for Web (Legacy)… (File › Export)  
  `{"preset":"GIF 128 Dithered|JPEG High|PNG-24|…"?,"format":"gif|png8|png24|jpeg|wbmp|webp"="png24","palette":"perceptual|selective|adaptive|restrictive|exact|systemMac|systemWindows|uniform"="selective…`
- `file.exrParts` ⛔ — EXR Parts Info  
  `{"path":str (the EXR file)}`
- `file.fileInfo` ⛔ — File Info… (File)  
  `{"title":str?,"author":str?,"authorTitle":str?,"description":str?,"keywords":[str]|"a; b"?,"copyright":str?,"copyrightStatus":"unknown|copyrighted|publicDomain"?,"copyrightUrl":str?} (no keys: read; t…`
- `file.generate.imageAssets` ⛔ — Image Assets (File › Generate)  
  `{"on":bool? (default: toggle),"dir":folder? (default <document>-assets next to the file)} → {enabled, files, errors}; layers named like "foo.png", "200% foo@2x.png", "48x48 icons/a.png8", "photo.jpg80…`
- `file.import.notes` ⛔ — Notes… (File › Import)  
  `{"path":".psd|.psb|.pcraft with notes"}`
- `file.import.variableDataSets` ⛔ — Variable Data Sets… (File › Import)  
  `{path, delimiter?} → {imported}: CSV header = variable names, each row a data set (first column may be the data-set name)`
- `file.import.videoFramesToLayers` ⛔ — Video Frames to Layers… (File › Import)  
  `{} → {}`
- `file.import.wiaSupport` ⛔ — WIA Support… (File › Import)  
  `{} → {available, devices, note}: acquire from a scanner/camera (Windows only)`
- `file.new` — New… (File)  
  `{"width":1..300000=1920,"height":1..300000=1080 (pixel counts are rounded),"mode":"rgb|gray|grayscale|cmyk|lab"="rgb","depth":8|16|32=8,"background":"white|black|backgroundColor|transparent|#rrggbb"="…`
- `file.newFromClipboard` ⛔ — New from Clipboard (File)  
  `{} (a new document the size of the clipboard image, holding it as one layer)`
- `file.openAs` ⛔ — Open As… (File)  
  `{"path":str,"as":"psd|png|jpg|tiff|…"? (decode as this format),"approveHighMemory":bool=false (explicitly approve high memory usage)}`
- `file.openAsSmartObject` ⛔ — Open as Smart Object… (File)  
  `{"path":str,"confirmDamage":bool=false (a damaged PSD waits for an answer, as File > Open's does)} (opens the file as a new untitled document named "<file name without its last extension>-N" with the …`
- `file.openExrParts` ⛔ — Open EXR Parts… (File)  
  `{"path":str (the EXR file),"view":"both|left|right"="both","part/<name>":bool (import this part as a layer),"group/<name>":bool (import this channel group as a layer),"precomp":bool=false (add the add…`
- `file.package` ⛔ — Package… (File)  
  `{"dir":folder,"format":"pcraft|psd|psb"="pcraft"} → {folder, document, links, missing} (copies the document and its linked files into <dir>/<name>/, relinked to Links/)`
- `file.placeEmbedded` ⛔ — Place Embedded… (File)  
  `{"path":str,"scale":%? (default: fit when larger than the canvas),"fit":bool? (default: Preferences > General > Resize Image During Place),"smartObject":bool? (default: Preferences > General > Always …`
- `file.placeLinked` ⛔ — Place Linked… (File)  
  `{"path":str,"scale":%?,"fit":bool? (default: Preferences > General > Resize Image During Place),"center":[x,y]?,"approveHighMemory":bool=false (explicitly approve high memory usage),"frame":id|false? …`
- `file.print` ⛔ — Print… (File)  
  `{"printerSettings":hex? (Windows driver settings),"printer":name? (default printer),"copies":1..999=1,"paper":"letter|legal|tabloid|a3|a4|a5|4x6|5x7"|[w,h] pt="letter","orientation":"portrait|landscap…`
- `file.print.page` ⛔ — Printer Page  
  `{"printer":name? (default printer),"printerSettings":hex?,"orientation":"portrait|landscape"? (turn the settings, or the printer's own, that way)} → {printer, paper: [w,h] pt, printable: [x,y,w,h] pt …`
- `file.print.printers` ⛔ — Printers  
  `{} → {supported, printers: [{name, default}]} (supported: Windows; elsewhere Print spools with lp)`
- `file.printOneCopy` ⛔ — Print One Copy (File)  
  `{} (the last Print settings, one copy; any Print key overrides)`
- `file.printers` ⛔ — Printers  
  `{} → {printers:[{name, default}], default:name|null} (the system spooler's printers; a name is Print's "printer")`
- `file.revealInFinder` ⛔ — Reveal in Finder  
  `{"document":index? (default active),"dryRun":bool=false}`
- `file.revert` ⛔ — Revert (File)  
  `{} (reloads the saved file as one undoable step)`
- `file.saveACopy` ⛔ — Save a Copy… (File)  
  `{"path":str (format from the extension),"quality":0..12? (JPEG),"jpegFormat":"baseline|optimized|progressive"? (JPEG; default baseline),"layers":bool=true,"overwrite":bool=false (replace the document'…`
- `file.scripts.browse` ⛔ — Browse… (File › Scripts)  
  `{"path":script file | "script":text | "steps":[[id,params]…]} (JSON action, or one `command.id {json}` per line) → {steps, ok, results}`
- `file.scripts.deleteAllEmptyLayers` ⛔ — Delete All Empty Layers (File › Scripts)  
  `{}`
- `file.scripts.flattenAllLayerEffects` ⛔ — Flatten All Layer Effects (File › Scripts)  
  `{}`
- `file.scripts.flattenAllMasks` ⛔ — Flatten All Masks (File › Scripts)  
  `{} (pixel layers; masks on other layer kinds are left)`
- `file.scripts.imageProcessor` ⛔ — Image Processor… (File › Scripts)  
  `{"source":"folder|current|open"="folder" (current processes a copy of the active document; open processes copies of all open documents, including unsaved edits; originals and history stay unchanged),"…`
- `file.scripts.loadFilesIntoStack` ⛔ — Load Files into Stack… (File › Scripts)  
  `{"paths":[str]|folder,"align":bool=false (Auto-Align Layers on them first),"createSmartObject":bool=false} → new document with one layer per file (inside one smart object with createSmartObject)`
- `file.scripts.scriptEventsManager` ⛔ — Script Events Manager… (File › Scripts)  
  `{"enabled":bool?,"add":{"event":"startApplication|newDocument|openDocument|saveDocument|closeDocument|print|export|everything","script":path?|"steps":[…]?,"name":str?}?,"remove":index?,"removeAll":boo…`
- `file.scripts.statistics` ⛔ — Statistics… (File › Scripts)  
  `{"mode":"mean|median|maximum|minimum|range|summation|variance|standardDeviation|skewness|kurtosis|entropy"="median","input":folder|[paths],"align":bool=false (Auto-Align first)} → new document with on…`

## select (35)

- `select.all` — All (Select)  
  `{}`
- `select.allLayers` — All Layers (Select)  
  `{}`
- `select.colorRange` — Color Range… (Select)  
  `{"select":"sampledColors|reds|yellows|greens|cyans|blues|magentas|highlights|midtones|shadows|skinTones|outOfGamut"="sampledColors","color":"#rrggbb"=foreground,"colors":["#rrggbb",…]?,"points":[[x,y]…`
- `select.convertToShape` — Convert to Shape  
  `{"tolerance":0.5..10 px=2} → shape.info`
- `select.deselect` — Deselect (Select)  
  `{}`
- `select.deselectLayers` — Deselect Layers (Select)  
  `{}`
- `select.drop` — Drop Floating Selection  
  `{} → {dropped, offset} (drops the floating piece into its layer and moves the selection with it, shrunk to the moved pixels: the selection limited to where the layer has pixels, as in Photoshop; a mas…`
- `select.editInQuickMaskMode` — Edit in Quick Mask Mode (Select)  
  `{"on":bool?=toggle}`
- `select.findLayers` — Find Layers (Select)  
  `{"name":str?} (filters the Layers panel by Name, a case-insensitive substring, selecting none of the matches; without `name` the panel's Name text is kept; replies with the matching layers)`
- `select.float` — Float Selection  
  `{"dx":px=0,"dy":px=0,"copy":bool=false,"stepName":string="Move" (History name of the step that drops the piece; blank or over 64 characters falls back to Move),"target":"pixels"|"mask"="pixels" (mask:…`
- `select.focusArea` — Focus Area… (Select)  
  `{"range":0..1=0.5,"noise":0..1=0,"sampleAllLayers":bool=true,"mode":"replace|add|subtract|intersect"="replace"}`
- `select.grow` — Grow (Select)  
  `{"tolerance":0..255=32,"sampleAllLayers":bool=false}`
- `select.inverse` — Inverse (Select)  
  `{}`
- `select.isolateLayers` — Isolate Layers (Select)  
  `{"on":bool? (default: toggle)} — Layers panel lists only the selected layers → {isolated, layers}`
- `select.lasso` — Lasso  
  `{"points":[[x,y],…],"mode":"replace|add|subtract|intersect"="replace","antiAlias":bool=true,"feather":px=0,"polygonal":bool=false,"historyName"?:text (1..64 characters with a visible one, no control, …`
- `select.loadLuminosity` — Load Luminosity  
  `{}`
- `select.loadSelection` — Load Selection… (Select)  
  `{"channel":index|name|"composite"|"red|green|blue|…"|"transparency"|"mask"|"vectorMask"|"quickMask"|"selection"|"targeted" (the Channels panel's target),"layer":id|name|{"name":str}|{"background":true…`
- `select.magicWand` — Magic Wand  
  `{"x":px,"y":px,"tolerance":0..255=32,"contiguous":bool=true,"antiAlias":bool=true,"sampleAllLayers":bool=false,"mode":"replace|add|subtract|intersect"="replace"} (samples the visible alpha, Quick Mask…`
- `select.magneticLasso` — Magnetic Lasso  
  `{"points":[[x,y],…] (≥3 fastening points in order; with trace=false, the finished outline),"width":1..256=10 (px: follows edges this close to the points),"contrast":1..100=10 (%: weaker edges are igno…`
- `select.modify.border` — Border… (Select › Modify)  
  `{"radius":1..200=1}`
- `select.modify.contract` — Contract… (Select › Modify)  
  `{"radius":1..500=1,"applyAtCanvasBounds":bool=false}`
- `select.modify.expand` — Expand… (Select › Modify)  
  `{"radius":1..500=1,"applyAtCanvasBounds":bool=false}`
- `select.modify.feather` — Feather… (Select › Modify)  
  `{"radius":0.1..1000=1,"applyAtCanvasBounds":bool=false}`
- `select.modify.smooth` — Smooth… (Select › Modify)  
  `{"radius":1..500=1,"applyAtCanvasBounds":bool=false}`
- `select.object` — Object Selection  
  `{"rect":[x,y,w,h] | "point":[x,y],"mode":"replace|add|subtract|intersect"="replace","sampleAllLayers":bool=false} (point: the Object Finder's object under the point, as hovering previews it)`
- `select.quick` — Quick Selection  
  `{"points":[[x,y],…],"size":px=30,"mode":"add|subtract|replace"="add","sampleAllLayers":bool=false,"enhanceEdge":bool=false}`
- `select.rect` — Rectangular Selection  
  `{"x":i32,"y":i32,"width":u32,"height":u32,"mode":"replace|add|subtract|intersect"="replace","ellipse":bool=false,"line":"row|column"?,"antiAlias":bool=true,"feather":px=0}`
- `select.refineEdge` — Refine Edge  
  `{"radius":px=0,"smartRadius":bool=false,"smooth":0..100=0,"feather":px=0,"contrast":0..100=0,"shiftEdge":-100..100=0,"decontaminate":bool=false,"amount":0..100=100,"output":"selection|layerMask|newLay…`
- `select.reselect` — Reselect (Select)  
  `{}`
- `select.saveSelection` — Save Selection… (Select)  
  `{"name":str?,"channel":"new"|index|name="new","document":index?,"operation":"new|replace|add|subtract|intersect"="new"}`
- `select.similar` — Similar (Select)  
  `{"tolerance":0..255=32,"sampleAllLayers":bool=false}`
- `select.sky` — Sky (Select)  
  `{"mode":"replace|add|subtract|intersect"="replace","sampleAllLayers":bool=true,"threshold":0..100=50 (higher = stricter),"softness":0..100=50 (edge softness)} → {selected, changed, coverage (0–1 of th…`
- `select.subject` — Subject (Select)  
  `{"sampleAllLayers":bool=false,"mode":"replace|add|subtract|intersect"="replace"} (samples the selected layer; the composite when no pixel layer is selected)`
- `select.toWorkPath` — Make Work Path  
  `{"tolerance":0.5..10 px=2} → {subpaths,knots}`
- `select.transformSelection` — Transform Selection (Select)  
  `{"rect":[x0,y0,x1,y1]? (frame; default = selection bounds),"quad"|"corners":[[x,y]×4]? (where the frame's corners go: distort/perspective),"matrix":[a,b,c,d,e,f]?,"scaleX":%=100,"scaleY":%=100,"rotate…`

## view (31)

- `view.clearCanvasGuides` — Clear Canvas Guides (View)  
  `{}`
- `view.clearGuides` — Clear Guides (View)  
  `{}`
- `view.clearSelectedArtboardGuides` — Clear Selected Artboard Guides (View)  
  `{} (guides inside the active artboard)`
- `view.clearSlices` — Clear Slices (View)  
  `{} (deletes every user and layer-based slice) → {cleared}`
- `view.colorSamplers.add` — Add Color Sampler  
  `{"x":f64,"y":f64,"size":1|3|5|11|31|51|101|"point"=1 (the Sample Size the readout averages over, in document pixels)} → the new point {index, number, position, rgb, cmyk}; errors at the 10-point limit…`
- `view.colorSamplers.clear` — Clear Color Samplers  
  `{}`
- `view.colorSamplers.delete` — Delete Color Sampler  
  `{"index":n}`
- `view.colorSamplers.list` — Color Samplers  
  `{"size":1|3|5|11|31|51|101|"point"=1 (Sample Size: each readout is the size × size average of document pixels around the point)} → {max, size, samplers:[{index, number, position, rgb, cmyk}]}`
- `view.colorSamplers.move` — Move Color Sampler  
  `{"index":n,"x":f64,"y":f64,"size":1|3|5|11|31|51|101|"point"=1}`
- `view.deleteGuide` — Delete Guide  
  `{"orientation":"horizontal|vertical","index":n}`
- `view.editGuide` — Edit Guide  
  `{"orientation":"horizontal|vertical","index":n,"newOrientation":"horizontal|vertical"?,"position":px or "<number><unit>"?,"color":name or "#rrggbb"?} (Edit Selected Guides: units and colours as for vi…`
- `view.gamutWarning` — Gamut Warning (View)  
  `{"on":bool=toggle,"threshold":deltaE=4,"profile":"<proof profile override>"}`
- `view.layerMask` — View Layer Mask  
  `{"layer":id?,"mode":"off"|"gray"|"overlay"|"toggleGray"|"toggleOverlay"="toggleGray","mask":"layer"|"filter"="layer" (filter: a smart object's filter mask)} (gray: the mask alone, ⌥-click its thumbnai…`
- `view.lockSlices` — Lock Slices (View)  
  `{"on":bool? (default: toggle)} → {locked}`
- `view.moveGuide` — Move Guide  
  `{"orientation":"horizontal|vertical","index":n,"position":px or "<number><unit>","toOrientation":"horizontal|vertical"?} (units as for view.newGuide; toOrientation turns the guide, its position then o…`
- `view.newGuide` — New Guide… (View)  
  `{"orientation":"horizontal|vertical","position":px or "<number><unit>","color":"lightBlue|lightRed|green|mediumBlue|yellow|magenta|cyan|lightGray|black" or "#rrggbb"?} (units px, in, cm, mm, pt, pc or…`
- `view.newGuideLayout` — New Guide Layout… (View)  
  `{"columns":n=0,"width":len?,"gutter":len=0,"rows":n=0,"height":len?,"rowGutter":len=gutter,"margin":len|[top,left,bottom,right]=0,"centerColumns":bool=false,"clearExisting":bool=false,"target":"docume…`
- `view.newGuidesFromShape` — New Guides From Shape (View)  
  `{"layer":id?}`
- `view.proofColors` — Proof Colors (View)  
  `{"on":bool=toggle}`
- `view.proofSetup` — Proof Setup…  
  `{"profile":"working-cmyk|srgb|display-p3|adobe-rgb-compat|prophoto-compat|linear-srgb|rec2020|gray-gamma-2.2|sgray|lab-d50|coated-cmyk" (or a path to an .icc file)="working-cmyk","intent":"perceptual|…`
- `view.proofSetup.colorBlindnessDeuteranopia` — Color Blindness - Deuteranopia-type (View › Proof Setup)  
  `{} (sets the proof and turns Proof Colors on)`
- `view.proofSetup.colorBlindnessProtanopia` — Color Blindness - Protanopia-type (View › Proof Setup)  
  `{} (sets the proof and turns Proof Colors on)`
- `view.proofSetup.legacyMacintoshRgb` — Legacy Macintosh RGB (Gamma 1.8) (View › Proof Setup)  
  `{} (sets the proof and turns Proof Colors on)`
- `view.proofSetup.workingBlackPlate` — Working Black Plate (View › Proof Setup)  
  `{} (sets the proof and turns Proof Colors on)`
- `view.proofSetup.workingCmyPlate` — Working CMY Plates (View › Proof Setup)  
  `{} (sets the proof and turns Proof Colors on)`
- `view.proofSetup.workingCyanPlate` — Working Cyan Plate (View › Proof Setup)  
  `{} (sets the proof and turns Proof Colors on)`
- `view.proofSetup.workingMagentaPlate` — Working Magenta Plate (View › Proof Setup)  
  `{} (sets the proof and turns Proof Colors on)`
- `view.proofSetup.workingYellowPlate` — Working Yellow Plate (View › Proof Setup)  
  `{} (sets the proof and turns Proof Colors on)`
- `view.resetRulerOrigin` — Reset Ruler Origin  
  `{} (zero point back at the image's top-left)`
- `view.setRulerOrigin` — Set Ruler Origin  
  `{"x":px,"y":px} (the rulers' zero point in document pixels; the rulers and Info panel measure from it)`
- `view.thirtyTwoBitPreviewOptions` — 32-bit Preview Options… (View)  
  `{"method":"exposureGamma|highlightCompression"="exposureGamma","exposure":-20..20=0,"gamma":0.1..9.99=1}`

## paint (28)

- `paint.artHistoryBrush` — Art History Brush  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.backgroundEraser` — Background Eraser  
  `{"points":[[x,y,pressure?],…],"size":px?,"hardness":0..1?,"brush":{…}?,"preset":name?,"sampling":"continuous|once|backgroundSwatch"="continuous","limits":"discontiguous|contiguous|findEdges"="contiguo…`
- `paint.blur` — Blur  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.bucket` — Paint Bucket  
  `{"x":px,"y":px,"tolerance":0..255=32,"contiguous":bool=true,"antiAlias":bool=true,"sampleAllLayers":bool=false,"contents":"foreground|pattern"="foreground","color":"#rrggbb"=foreground,"pattern":id|na…`
- `paint.burn` — Burn  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.cloneStamp` — Clone Stamp  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.colorReplacement` — Color Replacement Tool  
  `{"points":[…],"brush":{…}?,"size":px?,"mode":"hue|saturation|color|luminosity"="color","sampling":"continuous|once|backgroundSwatch"="continuous","limits":"contiguous|discontiguous|findEdges"="contigu…`
- `paint.contentAwareMove` — Content-Aware Move  
  `{"offset":[dx,dy] (how far the selection was dragged),"mode":"move|extend"="move","structure":1..7=4 (3..7 copy the content exactly but for a band about a patch wide along its edge; 2 widens the band,…`
- `paint.dodge` — Dodge  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.gradient` — Gradient  
  `{"from":[x,y],"to":[x,y],"style":"linear|radial|angle|reflected|diamond"="linear","colors":["#rrggbb",…]? (evenly spaced),"gradient":preset name?,"stops":[[t,"#rrggbb"|"foreground"|"background"],…]?,"…`
- `paint.healingBrush` — Healing Brush  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.historyBrush` — History Brush  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.magicEraser` — Magic Eraser  
  `{"x":px,"y":px,"tolerance":0..255=32,"antiAlias":bool=true,"contiguous":bool=true,"sampleAllLayers":bool=false,"opacity":1..100=100}`
- `paint.mixerBrush` — Mixer Brush  
  `{"points":[…] (long segments are interpolated),"brush":{…}?,"preset":name?,"size":0.5..5000 px?,"wet":0..100=brush.mixer.wet,"load":0..100=brush.mixer.load,"mix":0..100=brush.mixer.mix,"flow":0..100=b…`
- `paint.mixerLoad` — Load Mixer Brush  
  `{"x":px,"y":px,"size":"point"|1|3|5|11|31|51|101=1,"sampleAllLayers":bool=brush.mixer.sampleAllLayers} → {"loaded":bool,"color"?:[r,g,b,a]} (loads the Mixer Brush reservoir from the canvas colour ther…`
- `paint.patch` — Patch  
  `{"offset":[dx,dy] (how far the selection was dragged),"mode":"source|destination"="source","contentAware":bool=false (fill the selection content-aware from the dragged-to place; a background job),"str…`
- `paint.patternStamp` — Pattern Stamp  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.pencil` — Pencil  
  `{"points":[[x,y,pressure?,tiltX?,tiltY?,rotation?,timeMs?,wheel?],…],"brush":{…}?,"preset":name?,"size":0.5..5000 px?,"opacity":0..1?,"color":"#rrggbb"?=foreground,"mode":"normal|multiply|screen|…|beh…`
- `paint.redEye` — Red Eye  
  `{"x":px, "y":px} | {"points":[[x,y],…] (at most 64)},"pupilSize":1..100=50,"darken":0..100=50,"layer":id?=active,"target":"pixels"|"mask"|"filterMask"|"quickMask"|{"channel":i} → {"damage":[x,y,w,h], …`
- `paint.remove` — Remove  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.setSymmetry` — Set Painting Symmetry  
  `{"mode":"vertical|horizontal|dual|diagonal","center":[x,y]?,"rotation":degrees=0}`
- `paint.sharpen` — Sharpen  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.smudge` — Smudge  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.sponge` — Sponge  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.spotHealing` — Spot Healing Brush  
  `{"points":[[x,y,pressure?],…],"size":1..5000 px=tool size,"hardness":0..100=tool hardness,"opacity":1..100=100,"flow":1..100=100,"spacing":1..1000 (% of size)=Brush Settings spacing,"smoothing":0..100…`
- `paint.stroke` — Brush Stroke  
  `{"points":[[x,y,pressure?,tiltX?,tiltY?,rotation?,timeMs?,wheel?],…],"brush":{…BrushSettings}?,"preset":name?,"size":0.5..5000 px?,"hardness":0..1?,"opacity":0..1?,"flow":0..1?,"fill":bool=false (fill…`
- `paint.symmetryDisable` — Disable Painting Symmetry  
  `{}`
- `paint.symmetryFromPath` — Make Symmetry Path  
  `{"name":"work"|"layer"|savedPathName="work"} — mirror Brush, Pencil and Eraser strokes across the path`

## path (27)

- `path.addAnchor` — Add Anchor Point  
  `{"name":str|"work"|"layer"="work","layer":id? (with "layer": a shape layer's path, a vector mask, or else type on a path's Type Path),"typePath":bool=false (with "layer": the Type Path even when the t…`
- `path.addToSelection` — Add Path to Selection  
  `{"name":str|"work"|"layer"="work","feather":px=0,"antiAlias":bool=true} (path.toSelection with mode "add")`
- `path.bendSegment` — Drag Segment  
  `{"name":str|"work"|"layer"="work","layer":id? (with "layer": a shape layer's path, a vector mask, or else type on a path's Type Path),"typePath":bool=false (with "layer": the Type Path even when the t…`
- `path.clippingPath.clear` — Clear Clipping Path  
  `{}`
- `path.clippingPath.set` — Clipping Path  
  `{"name":savedPathName,"flatness":0..100=0} (PSD export clipping path)`
- `path.convertPoint` — Convert Point  
  `{"name":str|"work"|"layer"="work","layer":id? (with "layer": a shape layer's path, a vector mask, or else type on a path's Type Path),"typePath":bool=false (with "layer": the Type Path even when the t…`
- `path.delete` — Delete Path  
  `{"name":str|"work"="work"}`
- `path.deleteAnchor` — Delete Anchor Point  
  `{"name":str|"work"|"layer"="work","layer":id? (with "layer": a shape layer's path, a vector mask, or else type on a path's Type Path),"typePath":bool=false (with "layer": the Type Path even when the t…`
- `path.fill` — Fill Path  
  `{"name":str|"work"|"layer"="work","layer":id? (pixel layer, default active),"color":"#rrggbb"=foreground,"opacity":0..100=100,"mode":"normal|multiply|…"="normal","feather":px=0,"antiAlias":bool=true}`
- `path.info` — Path Info  
  `{"name":str|"work"|"layer"="work"} → {name,path}`
- `path.intersectWithSelection` — Intersect Path with Selection  
  `{"name":str|"work"|"layer"="work","feather":px=0,"antiAlias":bool=true} (path.toSelection with mode "intersect")`
- `path.list` — List Paths  
  `{} → {paths:[{name,knots,subpaths}],workPath,clippingPath,layerPath (active layer's shape path / vector mask),typePath (active type layer's Type Path, if it is on a path)}`
- `path.mergeShapeComponents` — Merge Shape Components  
  `{"name":str|"work"|"layer"="work","layer":id? (with "layer": a shape layer's path, a vector mask, or else type on a path's Type Path),"typePath":bool=false (with "layer": the Type Path even when the t…`
- `path.moveAnchors` — Drag Anchor Points  
  `{"name":str|"work"|"layer"="work","layer":id? (with "layer": a shape layer's path, a vector mask, or else type on a path's Type Path),"typePath":bool=false (with "layer": the Type Path even when the t…`
- `path.moveHandle` — Drag Direction Point  
  `{"name":str|"work"|"layer"="work","layer":id? (with "layer": a shape layer's path, a vector mask, or else type on a path's Type Path),"typePath":bool=false (with "layer": the Type Path even when the t…`
- `path.rename` — Rename Path  
  `{"name":str|"work"="work","to":str} (renaming the work path saves it)`
- `path.set` — Set Path  
  `{"name":str|"work"="work","path":{…},"op":"combine|subtract|intersect|exclude"? (append to the existing path with this op instead of replacing)}. path: {"subpaths":[{"closed":bool=true,"op":"combine|s…`
- `path.setOperation` — Path Operation  
  `{"name":str|"work"|"layer"="work","layer":id? (with "layer": a shape layer's path, a vector mask, or else type on a path's Type Path),"typePath":bool=false (with "layer": the Type Path even when the t…`
- `path.stroke` — Stroke Path  
  `{"name":str|"work"|"layer"="work","layer":id? (pixel layer),"tool":"brush|pencil|eraser|backgroundEraser|cloneStamp|patternStamp|healingBrush|spotHealingBrush|historyBrush|blur|sharpen|smudge|dodge|bu…`
- `path.style.copyFill` — Copy Fill  
  `{} (copies active shape layer fill)`
- `path.style.copyStroke` — Copy Complete Stroke  
  `{} (copies active shape layer stroke)`
- `path.style.pasteFill` — Paste Fill  
  `{"layer":id?} (pastes copied fill onto active shape layer)`
- `path.style.pasteStroke` — Paste Complete Stroke  
  `{"layer":id?} (pastes copied stroke onto active shape layer)`
- `path.subtractFromSelection` — Subtract Path from Selection  
  `{"name":str|"work"|"layer"="work","feather":px=0,"antiAlias":bool=true} (path.toSelection with mode "subtract")`
- `path.toSelection` — Make Selection from Path  
  `{"name":str|"work"|"layer"="work","feather":px=0,"antiAlias":bool=true,"mode":"replace|add|subtract|intersect"="replace"}`
- `path.toShape` — Make Shape from Path  
  `{"name":str|"work"|"layer"="work" (the Work Path becomes the shape's path; a saved path stays) | "path":{subpaths} (inline; not with name),"consumeWorkPath":bool=false (with path: it was drawn into th…`
- `path.transform` — Free Transform Path  
  `{"name":str|"work"|"layer"="work","layer":id? (with layer target),"vectorMask":bool=false (with the layer target: its vector mask's path, not a shape layer's path),"matrix":[a,b,c,d,e,f] | "quad":[[x,…`

## actions (27)

- `actions.allowToolRecording` — Allow Tool Recording  
  `{"enabled":bool?=toggle} → {enabled:bool}. Opt in to recording painting-tool strokes (off initially). Existing pending steps are committed under the previous mode. Painting, history and the journal ar…`
- `actions.assignSet` — Move to Set  
  `{"action":name|index, "set":name|null} → {action, set}. The set folder the Actions panel shows the action under (what Load Actions fills and Save Actions writes); null takes it out of any set.`
- `actions.conditional` — Conditional  
  `{"if":condition, "then":action name|null, "else":action name|null} → {if, holds, played, ran?, failed?}. Photoshop's Insert Conditional: conditions always|never|isOpen|landscape|square|portrait|modeIs…`
- `actions.delete` — Delete Action  
  `{"action":name|index, "step":index?} → {deleted:name} or {action, deletedStep, steps:count}. step is 0-based, including pending recorded steps. Whole-action deletion is refused while recording.`
- `actions.dialog` — Toggle Step Dialog  
  `{"action":name|index, "step":index?, "enabled":bool?} → {action, dialogs:[step…]}. The Actions panel's dialog toggle: the desktop shell shows the step's dialog, seeded with its recorded params, and re…`
- `actions.duplicate` — Duplicate Action  
  `{"action":name|index,"step":index?} or {"set":name} → {action?,index?,step?,steps?,set?,actions?}. Copy an action, step or named set below the source. Copies retain settings and flags, and leave short…`
- `actions.get` — Get Action  
  `{"action":name|index} → {name, steps:[[id, params]…], disabled:[step…], dialogs:[step…], set:name|null, color:str} (steps is the shape file.automate.batch and droplets take; disabled lists the 0-based…`
- `actions.insert` — Insert Step  
  `{"action":name|index, "id":command id, "params":{}?, "at":index?=end} → {action, step, id, steps}. Inserts a step at the 0-based position (the reference application's Insert Stop… with id actions.stop…`
- `actions.insertMenuItem` — Insert Menu Item…  
  `{"action":name|index,"id":menu command,"at":index?,"eventKind":"name"|"code"="name"} → {action,step,id,steps}. Records an unambiguous supported menu event without settings. Image Size and mapped filte…`
- `actions.insertPath` — Insert Path  
  `{"action":name|index,"name":"work"|"layer"|saved path name,"at":index?} → {action,step,id,steps}. Snapshot exactly the selected path as a path.set work-path step, preserving cubic handles and path opt…`
- `actions.list` — List Actions  
  `{} → {actions:[{name, steps:count, set:name|null}], sets:[name…] (every set in panel order, empty ones too), recording:name|null, toolRecording:bool}`
- `actions.load` — Load Actions…  
  `{"path":".atn file"?,"data":base64 bytes?,"set":name? (override the file's set name),"replace":bool=true (replace the actions of a set of the same name),"encoding":"auto"|label="auto" (the encoding of…`
- `actions.menuItem` — Menu Item  
  `{"id":menu command,"eventKind":"name"|"code"="name"} (a descriptor-free Image Size or unambiguous mapped filter menu event; desktop playback asks for settings when needed, headless playback only runs …`
- `actions.move` — Move Action or Step  
  `{"action":name|index, "step":index?, "to":index}. Move a step within its action, or the action itself. to is the final zero-based index. Pending recorded steps can be moved.`
- `actions.newSet` — New Set  
  `{"name":str? (default "Set N")} → {set}. An empty set folder in the Actions panel, as Photoshop's New Set… makes; New Action records into the selected set (actions.record's `set`). Save Actions… (acti…`
- `actions.photoshopStep` — Photoshop Step  
  `{"event":id,"name":str,"descriptor":base64?} (a step from a .atn file PhotoCraft has no command for: fails at playback, written back by actions.save)`
- `actions.play` — Play Action  
  `{"action":name|index, "from":step?} → {action, ran, failed?:{step, id, error}}. step and from are 0-based; steps switched off with actions.toggle are skipped. Stops at the first error (the command sti…`
- `actions.record` — Record Action  
  `{"name":str? (new action, default "Action N"),"set":name? (the set it goes in, as New Action records into the selected set)} or {"action":name|index} (append) → {action, index}`
- `actions.recordAgain` — Record Again  
  `{"action":name|index,"step":index,"params":{new settings},"revision":u64?} → {action,step,id,result}. Replays the selected command and stores its new settings only after success, preserving its enable…`
- `actions.rename` — Rename Action  
  `{"action":name|index, "name":str} → {action, index}. The name must not be empty or whitespace-only and must be unique. Nested Play Action steps and the action's function key follow the rename.`
- `actions.save` — Save Actions…  
  `{"path":".atn file"? (else the bytes come back as base64 `data`),"set":name? (that set's actions, none for an empty New Set set; default: every action, as the set "PhotoCraft Actions"),"action":name|i…`
- `actions.setColor` — Set Action Color  
  `{"action":name|index, "color":""|"red"|"orange"|"yellow"|"green"|"blue"|"violet"|"gray"} → {action, color}. The Button Mode colour. Empty clears it.`
- `actions.setHistory` — Set Actions History  
  `{"singleState":bool} → {singleState}. Persist Create a single history state (default true). Playback Options can use this setting without changing its performance mode.`
- `actions.setPlayback` — Playback Options  
  `{"performance":"accelerated"|"step"|"pause"?, "seconds":1..60?, "singleState":bool?} → {performance, seconds, singleState}. The Actions panel menu's Playback Options, saved in preferences (`actions.pe…`
- `actions.stop` — Stop Recording  
  `{} → {action, steps:count} (steps recorded since actions.record, queries and action-editing commands omitted)`
- `actions.stopMessage` — Stop  
  `{"message":str,"allowContinue":bool=false} (Photoshop's Insert Stop: a step that shows the message; headless playback continues when allowContinue is set and otherwise stops the action with the messag…`
- `actions.toggle` — Toggle Action Steps  
  `{"action":name|index, "step":index?, "enabled":bool?} → {action, disabled:[step…]}. Switch one 0-based step (including pending recorded steps) on or off for playback, Batch and droplets; omitted enabl…`

## channel (22)

- `channel.delete` — Delete Channel  
  `{"channel":index|name?=targeted}`
- `channel.duplicate` — Duplicate Channel…  
  `{"channel":index|name|"red|…"|"composite"|"quickMask","name":str?,"document":index|"new"?=active,"invert":bool=false}`
- `channel.list` — Channels  
  `{}`
- `channel.merge` — Merge Channels…  
  `{"mode":"rgb|cmyk|lab"="rgb","documents":[index,…]?=open grayscale docs of the active size,"name":str?}`
- `channel.mergeSpot` — Merge Spot Channel  
  `{"channel":index|name?=targeted or first spot}`
- `channel.move` — Reorder Channel  
  `{"channel":index|name,"to":index}`
- `channel.new` — New Channel…  
  `{"name":str?,"fill":"black|white|selection"="black","color":"#rrggbb"="#ff0000","opacity":0..100=50,"indicates":"masked|selected"="masked"}`
- `channel.newSpot` — New Spot Channel…  
  `{"name":str?,"color":"#rrggbb"="#ff0000","solidity":0..100=0,"fromSelection":bool=true}`
- `channel.options` — Channel Options…  
  `{"channel":index|name|"quickMask"|"mask","name":str?,"indicates":"masked|selected|spot"?,"color":"#rrggbb"?,"opacity":0..100?,"solidity":0..100?} ("mask": Layer Mask Display Options, the rubylith's co…`
- `channel.rename` — Rename Channel  
  `{"channel":index|name,"name":str}`
- `channel.setVisible` — Channel Visibility  
  `{"channel":"composite"|"red|…"|index|name|"quickMask","visible":bool?=toggle}`
- `channel.split` — Split Channels  
  `{"closeOriginal":bool=true}`
- `channel.target` — Target Channel  
  `{"channel":"composite"|"mask"|"vectorMask"|"red|green|blue|…"|index|name|{"color":index|name}|{"alpha":index}="composite","colors":[index,…]?,"extend":bool=false} (a color object selects only a native…`
- `channel.target.composite` — Target Composite Channel  
  `{}`
- `channel.target.layerMask` — Target Layer Mask  
  `{}`
- `channel.target.slot3` — Target Channel 3  
  `{}`
- `channel.target.slot4` — Target Channel 4  
  `{}`
- `channel.target.slot5` — Target Channel 5  
  `{}`
- `channel.target.slot6` — Target Channel 6  
  `{}`
- `channel.target.slot7` — Target Channel 7  
  `{}`
- `channel.target.slot8` — Target Channel 8  
  `{}`
- `channel.target.slot9` — Target Channel 9  
  `{}`

## brush (21)

- `brush.defineFromSelection` — Define Brush Preset…  
  `{"name":string}`
- `brush.get` — Get Brush  
  `{}`
- `brush.mixer.autoClean` — Mixer Brush Auto-Clean  
  `{"on":bool? (none: toggle)} → {"on":bool} (the Mixer Brush's Clean the brush after each stroke)`
- `brush.mixer.autoLoad` — Mixer Brush Auto-Load  
  `{"on":bool? (none: toggle)} → {"on":bool} (the Mixer Brush's Load the brush after each stroke)`
- `brush.mixer.clean` — Clean Mixer Brush  
  `{}`
- `brush.mixer.load` — Load Mixer Brush  
  `{"color":"#rrggbb"|[r,g,b,a?] 0..1?=foreground}`
- `brush.mixer.sample` — Sample Mixer Brush  
  `{"points":[[x,y,pressure?,tiltX?,tiltY?,rotation?]],"sampleAllLayers":bool=brush setting,"size":px?,"target":"pixels"|"mask"|"quickMask"|{"channel":i}}`
- `brush.mixer.sampleAllLayers` — Mixer Brush Sample All Layers  
  `{"on":bool? (none: toggle)} → {"on":bool} (the Mixer Brush's Sample All Layers)`
- `brush.presets.delete` — Delete Brush Preset  
  `{"name":string}`
- `brush.presets.deleteGroup` — Delete Brush Group  
  `{"group":string,"folder":[name]? (delete this nested folder instead)} → {deleted, count}`
- `brush.presets.importAbr` — Import Brushes…  
  `{"path":".abr file"?,"data":base64 bytes?,"group":string?=file name,"replace":bool=false (first delete the non-built-in presets of a group of the same name; false imports beside it as <group> (2)),"se…`
- `brush.presets.importImage` — Import Brush from Image…  
  `{"path":"image file (PNG, JPEG, TIFF, PSD…)"?,"data":base64 bytes?,"fileName":string? (with data: the file's name, for its format and the default preset name),"name":string?=file name,"select":bool=tr…`
- `brush.presets.list` — List Brush Presets  
  `{"full":bool=false}`
- `brush.presets.move` — Move Brush  
  `{"name":string,"group":string?=its group ("" = ungrouped),"folder":[name]? (nested folder names in the group, outermost first; [] = the group itself)=before's folder, else its own if it stays in its g…`
- `brush.presets.moveGroup` — Move Brush Group  
  `{"group":string,"folder":[name]? (move this nested folder instead),"into":{"group":string?,"folder":[name]?}? (move it inside that folder of that group, [] = directly in the group; no group = out to t…`
- `brush.presets.rename` — Rename Brush  
  `{"name":string,"newName":string} → {name}`
- `brush.presets.renameGroup` — Rename Brush Group  
  `{"group":string,"folder":[name]? (rename this nested folder instead),"newName":string} → {group, folder?}`
- `brush.presets.save` — Save Brush Preset  
  `{"name":string,"brush":{…BrushSettings}?=current brush,"captureSize":bool=true (false: picking it keeps the tool's size),"toolSettings":bool=true (false: picking it keeps the tool's mode, opacity, flo…`
- `brush.presets.setCurrent` — Set Current Brush Preset  
  `{"name":string}`
- `brush.presets.update` — Update Brush Preset  
  `{"name":string?=the preset the current brush was picked from,"brush":{…BrushSettings}?=current brush}`
- `brush.texturePattern` — Brush Texture Pattern  
  `{"pattern":id|name,"scale":1..1000?,"enabled":bool=true} (sets the session brush's Texture to that pattern)`

## layerComp (14)

- `layerComp.apply` — Apply Layer Comp  
  `{"comp":id|name|{"index":int}|{"id":uint}|{"ordinal":"Trgt|Nxt|Prvs|Frst|Lst|Al"}? (default: last applied; typed index is one-based panel order, invalid indexes do nothing)} → {comp, missingLayers}`
- `layerComp.delete` — Delete Layer Comp  
  `{"comp":id|name?}`
- `layerComp.duplicate` — Duplicate Layer Comp  
  `{"comp":id|name?} → {comp}`
- `layerComp.list` — List Layer Comps  
  `{} → {comps:[{id,name,comment,visibility,position,appearance,layers,missingLayers}],lastApplied,hasLastDocumentState}`
- `layerComp.new` — New Layer Comp…  
  `{"name":str="Layer Comp N","comment":str="","visibility":bool=true,"position":bool=true,"appearance":bool=true} → {comp}`
- `layerComp.next` — Apply Next Layer Comp  
  `{}`
- `layerComp.previous` — Apply Previous Layer Comp  
  `{}`
- `layerComp.rename` — Rename Layer Comp  
  `{"comp":id|name?,"name":str}`
- `layerComp.reorder` — Reorder Layer Comp  
  `{"comp":id|name?,"index":integer (zero-based final position)}`
- `layerComp.restoreLastDocumentState` — Restore Last Document State  
  `{}`
- `layerComp.setComment` — Layer Comp Comment  
  `{"comp":id|name?,"comment":str}`
- `layerComp.setOptions` — Layer Comp Options…  
  `{"comp":id|name?,"visibility":bool?,"position":bool?,"appearance":bool?,"name":str?,"comment":str?}`
- `layerComp.update` — Update Layer Comp  
  `{"comp":id|name|"*"? (default: last applied; "*" = all),"what":"all|visibility|position|appearance"="all"}`
- `layerComp.updateWarnings` — Layer Comp Warnings  
  `{"comp":id|name? (default: every comp; limits the report and the clear to that comp),"clear":bool=false (drop states of deleted layers)} → {warnings:[{comp,name,missingLayers}],count}`

## history (14)

- `history.clear` — Clear History  
  `{} → {states,current,label}: removes every History state but the current one without changing the image; Edit › Undo restores them`
- `history.deleteSnapshot` — Delete Snapshot  
  `{"snapshot":id} → {snapshot,snapshots}: the document and its history are unchanged`
- `history.deleteState` — Delete State  
  `{"state":index?} (History entry, 0 = oldest; default the current state) → {states,current}: removes the state and every later one (with Allow Non-Linear History only that state, a later dimmed one too…`
- `history.newDocument` — New Document from State  
  `{"state":index?,"name":str?} (History entry, 0 = oldest; default the current state) → {document,name}`
- `history.newSnapshot` — New Snapshot  
  `{"name":str?="Snapshot N","from":"fullDocument"|"mergedLayers"|"currentLayer"="fullDocument","replaceExisting":bool=false (drop snapshots of the same name first)} → {snapshot,name}: a named copy of th…`
- `history.options` — History Options…  
  `{"automaticallyCreateFirstSnapshot":bool?,"automaticallyCreateNewSnapshotWhenSaving":bool?,"allowNonLinearHistory":bool?,"showNewSnapshotDialogByDefault":bool?,"makeLayerVisibilityChangesUndoable":boo…`
- `history.redo` — Redo  
  `{} (the same action as `edit.redo`)`
- `history.renameSnapshot` — Rename Snapshot  
  `{"snapshot":id,"name":str} → {snapshot,name}`
- `history.selectSnapshot` — Select Snapshot  
  `{"snapshot":id} → {snapshot,name}: the document returns to the snapshot as a new history state named after it`
- `history.selectState` — Select History State  
  `{"state":index} (History entry as the panel lists them: 0 = oldest, then the current state, then the redo states) → {state,changed,current?}: returns the document to that state in one step; the states…`
- `history.setSource` — Set History Brush Source  
  `{"state":row} | {"snapshot":id} (state: a History panel row, 0 = oldest state, then the current one, then the greyed redo states; snapshot: a history.newSnapshot id) → {state,label} | {snapshot,name}:…`
- `history.stepBackward` — Step Backward  
  `{} → {states,current,label}: makes the previous History state current (Err when there is none)`
- `history.stepForward` — Step Forward  
  `{} → {states,current,label}: makes the next History state current (Err when there is none)`
- `history.undo` — Undo  
  `{} (the same action as `edit.undo`)`

## tools (13)

- `tools.decreaseBrushHardness` — Decrease Brush Hardness  
  `{}`
- `tools.decreaseBrushSize` — Decrease Brush Size  
  `{}`
- `tools.defaultColors` — Default Foreground and Background Colors  
  `{}`
- `tools.firstBrush` — First Brush  
  `{}`
- `tools.increaseBrushHardness` — Increase Brush Hardness  
  `{}`
- `tools.increaseBrushSize` — Increase Brush Size  
  `{}`
- `tools.lastBrush` — Last Brush  
  `{}`
- `tools.nextBrush` — Next Brush  
  `{}`
- `tools.previousBrush` — Previous Brush  
  `{}`
- `tools.rotateBrush` — Rotate Brush Tip  
  `{"degrees":-360..360 (positive anticlockwise; ← / → while painting send 1, ⇧ 15)}`
- `tools.setBrush` — Set Brush  
  `{"preset":name?,"reset":bool?,…BrushSettings fields (camelCase, deep-merged; pose.overrideTiltX/Y:bool; pose.overrideTilt:legacy combined alias; opacity floors at 0.01)}`
- `tools.setColors` — Set Colors  
  `{"foreground":"#rrggbb"|[r,g,b,a?]?,"background":same?,"foregroundCmyk":[c,m,y,k]? (inks 0..1 the foreground was picked as: a CMYK document is filled with exactly these),"backgroundCmyk":same?}`
- `tools.swapColors` — Switch Foreground and Background Colors  
  `{}`

## gradient (12)

- `gradient.fill.create` — Gradient (Live)  
  `{"from":[x,y],"to":[x,y],"style":"linear|radial|angle|reflected|diamond"="linear","gradient":preset name?,"stops":[[t,"#rrggbb"|"foreground"|"background"],…]?,"transparency":[[t,0..100],…]? (default: …`
- `gradient.fill.get` — Gradient Fill Settings  
  `{"layer":id?} → {"style","angle","scale":%,"offset":[%,%],"reverse","dither","align","from":[x,y],"to":[x,y],"stops":[[t,"#hex"]],"transparency":[[t,%]],"midpoints":[…]}`
- `gradient.fill.set` — Edit Gradient Fill  
  `{"layer":id?,"from":[x,y]?,"to":[x,y]?,"style":"linear|radial|angle|reflected|diamond"?,"angle":deg?,"scale":%?,"offset":[x%,y%]?,"reverse":bool?,"dither":bool?,"align":bool?,"stops":[[t,"#rrggbb"|"#r…`
- `gradient.fill.stop` — Edit Gradient Stop  
  `{"layer":id?,"action":"add|move|delete|color|opacity|midpoint","kind":"color|opacity"="color","index":stop (midpoint: segment) number,"location":0..1 (midpoint: of the segment),"color":"#rrggbb"|[r,g,…`
- `gradient.presets.apply` — New Gradient Fill Layer from Preset  
  `{"preset":name?=current|"stops":[[t 0..1,"#rrggbb"|"foreground"|"background"],…],"transparency":[[t,opacity 0..100],…]?,"angle":deg=90,"style":"linear|radial|angle|reflected|diamond"="linear","scale":…`
- `gradient.presets.edit` — Edit Gradient Presets  
  `{"action":"rename|delete|move|newGroup|renameGroup|deleteGroup","preset":name|[names] (rename/delete/move),"group":name? (narrows the lookup; the group for renameGroup/deleteGroup),"name":str (rename:…`
- `gradient.presets.importGrd` — Import Gradients…  
  `{"path":".grd file"?,"data":base64 bytes?,"group":string?=file name,"replace":bool=false (first delete a group of the same name; false imports beside it as <group> (2))} → {group, imported, count, war…`
- `gradient.presets.list` — Gradient Presets  
  `{} → {groups:[{name,presets:[{name,stops,transparency}]}],current}`
- `gradient.presets.new` — New Gradient Preset  
  `{"name":str="Custom","group":name?=first,"stops":[[t 0..1,"#rrggbb"|"foreground"|"background"],…],"transparency":[[t,opacity 0..100],…]? (default: the current gradient)}`
- `gradient.presets.reset` — Restore Default Gradients  
  `{"append":bool=false}`
- `gradient.presets.select` — Select Gradient  
  `{"preset":name|"stops":[[t 0..1,"#rrggbb"|"foreground"|"background"],…],"transparency":[[t,opacity 0..100],…]?,"group":name?,"applyToLayer":bool=true (also recolours a selected Gradient Fill layer, or…`
- `gradient.presets.stop` — Edit Gradient Stop  
  `{"action":"add|move|delete|color|opacity","kind":"color|opacity"="color","index":stop number,"location":0..1,"color":"#rrggbb"|"foreground"|"background" (add: default the colour there),"opacity":0..10…`

## swatches (12)

- `swatches.add` — New Swatch…  
  `{"color":"#rrggbb"|{"model":"rgb|hsb|cmyk|lab|gray","values":[rgb 0..255 | hue°,s%,b% | c%,m%,y%,k% | L,a,b | k%]}?=foreground,"name":str?="Color Swatch N","group":name?=first (created when missing),"…`
- `swatches.delete` — Delete Swatch  
  `{"swatch":name (or "index":n across all groups),"group":name? (narrows the name lookup); "swatch" may be a list of names} → {deleted:[names]}`
- `swatches.deleteGroup` — Delete Swatch Group  
  `{"group":name,"keepSwatches":bool=false (move its swatches into the group above)} → {group,deleted|kept}`
- `swatches.export` — Export Swatches…  
  `{"format":"aco|act|ase"?=from path, else aco,"path":file? (else the bytes come back as base64 `data`),"group":name? (only that group),"swatches":[names]? (only these)} → {format,count,bytes,warnings,p…`
- `swatches.import` — Import Swatches…  
  `{"path":".aco, .act or .ase file"?,"data":base64 bytes?,"format":"aco|act|ase"? (detected; an .act by its .act path or its 768/772-byte length),"mode":"append|replace"="append","group":str?=file name …`
- `swatches.list` — Swatches  
  `{} → {groups:[{name,swatches:[{name,model,values,hex,kind?}]}],count}. values are in Color Picker units; hex is the colour in the RGB working space.`
- `swatches.move` — Move Swatch  
  `{"swatch":name (or "index":n across all groups),"group":name? (narrows the name lookup),"to":group?=its own group,"position":n?=end} → {group,position}`
- `swatches.newGroup` — New Swatch Group…  
  `{"name":str="Group" (made unique),"swatches":[names]? (moved into the new group)} → {group,moved}`
- `swatches.rename` — Rename Swatch…  
  `{"swatch":name (or "index":n across all groups),"group":name? (narrows the name lookup),"name":str} → {name}`
- `swatches.renameGroup` — Rename Swatch Group…  
  `{"group":name,"name":str} → {group}`
- `swatches.reset` — Reset Swatches  
  `{"append":bool=false (add the defaults instead of replacing the library)} → {groups,count}`
- `swatches.use` — Use Swatch  
  `{"swatch":name (or "index":n across all groups),"group":name? (narrows the name lookup),"target":"foreground|background"="foreground"} → {swatch,target,hex}. CMYK, Lab and gray swatches are converted …`

## document (11)

- `document.activate` — Activate Document  
  `{"document":index|{"index":uint}} or {"offset":int} (numeric document: zero-based tab index; typed index: one-based opening order; offset: places after the active document in opening order, before it …`
- `document.inspect` — Inspect Document  
  `{"document":index?}`
- `document.move` — Move Document  
  `{"document":index?,"to":index}`
- `document.pixel` — Read Composite Pixel  
  `{"x":i32,"y":i32}`
- `document.presets.delete` — Delete Document Preset  
  `{"name":str}`
- `document.presets.get` — Get Document Preset  
  `{"name":str} -> {preset,params} (params for file.new; no document is created)`
- `document.presets.list` — List Document Presets  
  `{}`
- `document.presets.save` — Save Document Preset  
  `{"name":str (trimmed, ASCII case-insensitive unique, 1..255 characters),"settings":{"width":px,"height":px,"resolution":ppi=72,"mode":"rgb|gray|cmyk|lab"="rgb","depth":8|16|32=8,"background":"white|bl…`
- `document.recent.add` — Add Recent Document Settings  
  `{"settings":{same fields as document.presets.save}} (File › New records each document it creates; newest first, max 20, duplicates collapsed)`
- `document.recent.list` — List Recent Document Settings  
  `{} -> {recent:[settings]} (newest first; each settings.command params minus unit/resolutionUnit go to file.new)`
- `document.sampleColor` — Sample Color  
  `{"x":f64,"y":f64,"size":"point"|1|3|5|11|31|51|101=1,"sampleLayer":"current"|"currentAndBelow"|"all"|"allNoAdjustments"|"currentAndBelowNoAdjustments"="all","zoom":f64? (the view zoom, 1 = 100 %: at 1…`

## shape (10)

- `shape.create` — New Shape Layer (Layer › New)  
  `{"kind":"rect|roundedRect|ellipse|polygon|star|line|path"="rect","rect":[x,y,w,h] (rect/roundedRect/ellipse/polygon/star),"radii":[tl,tr,br,bl]|r (roundedRect=10),"sides":3..100=5,"starRatio":0..1 (st…`
- `shape.edit` — Edit Shape  
  `{"layer":id?,"path":{…}? (replaces; drops live shape),"kind":str?,"rect":[x,y,w,h]?,"radii":[tl,tr,br,bl]|r?,"sides":n?,"starRatio":r?,"cornerRadius":px?,"from":[x,y]?,"to":[x,y]?,"weight":px? (live-s…`
- `shape.info` — Shape Layer Info  
  `{"layer":id?} → {layer,name,kind,path,fill,stroke,live,bounds:[x,y,w,h]}`
- `shape.presets.edit` — Edit Shape Presets  
  `{"action":"rename|delete|move|newGroup|renameGroup|deleteGroup","preset":name|[names] (rename/delete/move),"group":name? (narrows the lookup; the group for renameGroup/deleteGroup),"name":str (rename:…`
- `shape.presets.importCsh` — Import Shapes  
  `{"path":str (.csh) | "data":str (base64),"group":str?} → {group,count,names}; appends a uniquely named group, never replaces existing presets`
- `shape.presets.list` — Shape Presets  
  `{} → {groups:[{name,shapes:[{name,id?,subpaths}]}]}`
- `shape.presets.new` — New Shape Preset  
  `{"name":str="Shape","id":str? (an imported library's opaque identity),"group":name?,"path":{…path}|"M x y L …" (preset path language)|"work"|saved path name? (default: work path, active shape layer or…`
- `shape.presets.place` — Place Custom Shape  
  `{"preset":name,"group":name?,"rect":[x,y,w,h]? (default: centred, half the canvas),"keepAspect":bool=true,"fill":…?=foreground,"stroke":…?,"name":str?,"addTo":layerId?,"op":"combine|subtract|intersect…`
- `shape.presets.reset` — Restore Default Shapes  
  `{"append":bool=false}`
- `shape.rasterize` — Rasterize Shape (Layer › Rasterize)  
  `{"layer":id?}`

## pattern (10)

- `pattern.delete` — Delete Pattern  
  `{"pattern":id|name} (library only; documents keep their copy)`
- `pattern.export` — Export Patterns…  
  `{"path":".pat file","patterns":[id|name]? (default: the whole library)}`
- `pattern.import` — Import Patterns…  
  `{"path":".pat file"?,"data":base64 bytes? (instead of a path)} → {imported:[ids],count}`
- `pattern.list` — Patterns  
  `{} → [{id,name,width,height,mode,depth,inDocument,inLibrary}]`
- `pattern.presets.apply` — New Pattern Fill Layer from Preset  
  `{"pattern":id|name?=selected,"scale":1..1000=100,"angle":deg=0} → {layer}`
- `pattern.presets.edit` — Edit Pattern Presets  
  `{"action":"rename|delete|move|newGroup|renameGroup|deleteGroup","preset":name|[names] (rename/delete/move),"group":name? (narrows the lookup; the group for renameGroup/deleteGroup),"name":str (rename:…`
- `pattern.presets.list` — Pattern Presets  
  `{} → {groups:[{name,patterns:[{id,name,width,height}]}],current}`
- `pattern.presets.new` — New Pattern Preset  
  `{"name":str?,"group":name?,"rect":[x0,y0,x1,y1]?} (Define Pattern from the selection/canvas into a group)`
- `pattern.presets.select` — Select Pattern  
  `{"pattern":id|name,"applyToLayer":bool=true (also changes a selected Pattern Fill layer)} (Fill and new Pattern Fill layers default to it)`
- `pattern.rename` — Rename Pattern  
  `{"pattern":id|name,"name":str}`

## style (7)

- `style.presets.apply` — Apply Style  
  `{"preset":name,"group":name?,"layers":[ids]?|"layer":id? (default: the selected layers),"add":bool=false (⇧-click: add to the existing effects)} → {layers,style}`
- `style.presets.edit` — Edit Style Presets  
  `{"action":"rename|delete|move|newGroup|renameGroup|deleteGroup","preset":name|[names] (rename/delete/move),"group":name? (narrows the lookup; the group for renameGroup/deleteGroup),"name":str (rename:…`
- `style.presets.exportAsl` — Export Styles…  
  `{"group":name? (only that group),"styles":[names]? (only these),"path":".asl file"? (else the bytes come back as base64 `data`)} → {count, bytes, patterns, warnings, path|data}`
- `style.presets.importAsl` — Import Styles…  
  `{"path":".asl file"?,"data":base64 bytes?,"group":string?=file name (a built-in group's name becomes "<name> 2": built-ins are never replaced),"replace":bool=true (replace a group of the same name)} →…`
- `style.presets.list` — Style Presets  
  `{} → {groups:[{name,presets:[{name,effects,blend,fillOpacity,opacity}]}]}`
- `style.presets.new` — New Style…  
  `{"name":str="Style","group":name?,"layer":id?,"includeEffects":bool=true,"includeBlending":bool=true,"effects":[[kind, params]]? (explicit list, e.g. the Layer Style dialog's pending state; overrides …`
- `style.presets.reset` — Restore Default Styles  
  `{"append":bool=false}`

## count (7)

- `count.add` — Add Count  
  `{"x":px,"y":px,"group":index?}`
- `count.clear` — Clear Count  
  `{"group":index|"all"=active}`
- `count.deleteGroup` — Delete Count Group  
  `{"group":index=active}`
- `count.move` — Move Count  
  `{"index":n,"group":index?,"to":[x,y]} | {"x":px,"y":px,"to":[x,y]}`
- `count.newGroup` — New Count Group  
  `{"name":str?,"color":"#rrggbb"|[r,g,b]?}`
- `count.remove` — Remove Count  
  `{"index":n,"group":index?} | {"x":px,"y":px,"radius":px=6}`
- `count.setGroup` — Count Group Options  
  `{"group":index=active,"name":str?,"color":"#rrggbb"|[r,g,b]?,"markerSize":1..10?,"labelSize":8..72?,"visible":bool?,"active":bool?}`

## slice (7)

- `slice.delete` — Delete Slice  
  `{"slice":id | "number":n | "slices":[id…]} → {deleted}`
- `slice.divide` — Divide Slice…  
  `{"slice":id | "number":n,"horizontal":n=1 (slices down),"vertical":n=1 (slices across); at most 10000 parts} → {slices}`
- `slice.fromGuides` — Slices From Guides  
  `{} (replaces every slice by the grid of the canvas guides) → {slices}`
- `slice.list` — List Slices  
  `{} → {slices:[{number,id,origin:auto|layer|user,name,rect:[x,y,w,h],kind,layer,url,alt,…,pieces?:[{number,name,rect}] (a stored slice's visible parts; number null when wholly covered)}], locked}`
- `slice.new` — Slice Tool  
  `{"rect":[x,y,w,h] | "x","y","width","height", plus Slice Options ("name","kind":"image|noImage|table","url","target","message","alt","cellText","cellTextIsHtml","background":"none|#rrggbb")?} → {slice…`
- `slice.promote` — Promote  
  `{"slice":id | "number":n} (auto or layer-based → user slice) → {slice}`
- `slice.set` — Slice Options…  
  `{"slice":id | "number":n (an auto slice is promoted), "name"?,"kind":"image|noImage|table"?,"url"?,"target"?,"message"?,"alt"?,"cellText"?,"cellTextIsHtml"?,"horizontalAlign":0..4?,"verticalAlign":0..…`

## timeline (7)

- `timeline.create` — Create Video Timeline  
  `{duration?:30, fps?:30} → {timeline}`
- `timeline.delete` — Delete Timeline  
  `{} → {timeline:null}`
- `timeline.info` — Timeline Info  
  `{} → {timeline}`
- `timeline.nextFrame` — Next Frame  
  `{} → {timeline}`
- `timeline.previousFrame` — Previous Frame  
  `{} → {timeline}`
- `timeline.setFrame` — Go to Frame  
  `{frame} → {timeline}`
- `timeline.setProps` — Timeline Settings  
  `{fps?, duration?, workStart?, workEnd?} → {timeline}`

## tool (5)

- `tool.presets.edit` — Edit Tool Presets  
  `{"action":"rename|delete","preset":name|[names],"name":str (rename)}`
- `tool.presets.list` — Tool Presets  
  `{"tool":name? (Current Tool Only)} → {presets:[{name,tool}]}`
- `tool.presets.new` — New Tool Preset…  
  `{"name":str?=tool (at most 255 characters; a taken name gets " 2", " 3"…),"tool":name ("crop" for Crop presets),"options":{…}? (opaque; "brush" defaults to the current brush for painting tools),"inclu…`
- `tool.presets.reset` — Reset Tool Presets  
  `{}`
- `tool.presets.select` — Select Tool Preset  
  `{"preset":name} → {name,tool,options} (applies "brush" and "foreground"; the shell switches tool and options)`

## cloneSource (5)

- `cloneSource.list` — Clone Sources  
  `{} → {active,sources:[{index,source,anchor,offset,layer,width,height,linked,rotation,flipH,flipV}],overlay}`
- `cloneSource.overlay` — Clone Source Overlay  
  `{"show":bool?,"opacity":0..100?,"clipped":bool?,"autoHide":bool?,"invert":bool?,"blend":"normal|darken|lighten|difference"?}`
- `cloneSource.resetTransform` — Reset Transform  
  `{"index":0..4?=active}`
- `cloneSource.select` — Select Clone Source  
  `{"index":0..4}`
- `cloneSource.set` — Set Clone Source  
  `{"index":0..4?=active,"source":[x,y]? (⌥-click; re-pairs with the next stroke),"offset":[dx,dy]?,"width":%?,"height":%?|"scale":[w%,h%]?,"linked":bool? (W/H link: a lone width or height scales the oth…`

## plugin (5)

- `plugin.install` — Install Plug-in… (Filter › Plug-ins)  
  `{"path":text,"data":json,"replace":bool=true} (path: a .wasm file, native only; data: the module as base64)`
- `plugin.list` — List Plug-ins  
  `{}`
- `plugin.reload` — Reload Plug-ins  
  `{"path":text} (a folder of .wasm plug-ins; default: the Plug-ins preference folder)`
- `plugin.remove` — Remove Plug-in  
  `{"id":text}`
- `plugin.run` — Run Plug-in  
  `{"id":text,"params":json} (plug-in parameters under "params" or at the top level; see plugin.list)`

## notes (4)

- `notes.add` — New Note  
  `{"x":px,"y":px,"text":str="","author":str="","color":"#rrggbb"|[r,g,b]=pale yellow,"open":bool=true}`
- `notes.delete` — Delete Note  
  `{"index":n}|{"all":true}`
- `notes.list` — Notes  
  `{} → notes (index, author, text, colour, position, open, modified)`
- `notes.set` — Edit Note  
  `{"index":n,"text":str?,"author":str?,"color":"#rrggbb"|[r,g,b]?,"x":px?,"y":px?,"open":bool?}`

## prefs (3)

- `prefs.get` — Get Preferences  
  `{"path":"section.key"?=everything (e.g. "performance.historyStates", "colorSettings.workingRgb")}`
- `prefs.reset` — Reset Preferences  
  `{"path":"section|section.key"?=everything}`
- `prefs.set` — Set Preferences  
  `{"path":"section.key","value":json} or {"values":{"section.key":json,…}} (validated; all or nothing)`

## measurementLog (3)

- `measurementLog.delete` — Delete Measurements  
  `{"rows":[ids]}|{"all":true}`
- `measurementLog.export` — Export Measurements…  
  `{"path":str? (CSV file; omitted → returns the CSV text),"rows":[ids]?}`
- `measurementLog.list` — Measurement Log  
  `{} → rows and columns`

## jobs (2)

- `jobs.cancel` — Cancel Background Job  
  `{"job":u64? (default: every running job)}`
- `jobs.list` — List Background Jobs  
  `{}`

## session (1)

- `session.inspect` — Inspect Session  
  `{}`

## command (1)

- `command.list` — List Commands  
  `{}`

## color (1)

- `color.profileMismatch` — Embedded Profile Mismatch  
  `{"action":"preserve|convert|discard|assignWorking"}`

## help (1)

- `help.checkForUpdates` — Check for Updates… (Help)  
  `{}`

## updates (1)

- `updates.status` — Update Check Status  
  `{}`

## variables (1)

- `variables.list` — List Variables  
  `{} → {defs,dataSets,active}`
