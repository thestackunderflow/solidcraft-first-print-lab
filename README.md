# Sticky-note tray: the free file from "SolidCraft Tutorial for Beginners"

The tray from The Stack Underflow video "SolidCraft Tutorial for Beginners: Ask Claude AI, Then Measure It".
You don't need Claude or a paid plan to use it.

**Get the file:** click [`sticky-note-tray.sc`](sticky-note-tray.sc), then the download button ("Download raw file").

## Change it to fit your pad

1. Measure your pad and add a little room. The video's pad is 76.2 mm (3 in) and the tray is 78 mm inside.
2. Open `sticky-note-tray.sc` in SolidCraft 0.72.0.
3. On the **Model** tab, open **Parameters**.
4. Change `inside` to your number. The outside follows by itself: it is `inside + 2 * wall`.
5. Measure the inside before you export.

| Name | Size |
|---|---|
| `inside` | 78 mm |
| `wall` (also the floor) | 2 mm |
| `height` | 17 mm |
| outside | 82 mm |

`sticky-note-tray.3mf` and `sticky-note-tray.stl` are the same tray at these sizes, ready for a slicer.

## The two messages from the video

1. Make an open tray for a sticky-note pad: 78 mm square, 17 mm tall, with 2 mm walls and a 2 mm floor. The opening faces up.
2. The pad has to fit inside, so make 78 mm the inside size. Name the sizes: inside = 78 mm, wall = 2 mm, height = 17 mm,
   and make the outside inside + 2 * wall.

## How it was checked

`lab/meshcheck.py` reads the STL or 3MF and checks the size, the volume, the inside width, the floor, and that the shape is
closed. Tray `B` is the 78 mm one:

    python3 -m lab.meshcheck sticky-note-tray.stl B
    python3 -m pytest -q tests

This tray was drawn in SolidCraft 0.72.0 on 25 December 2026 without AI; a script moved the mouse. Nothing was printed, so test
the fit yourself. SolidCraft's release notes say to keep a copy of a design before saving it in 0.72.0.
