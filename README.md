# My Paint Application

A paint program made with Python, Tkinter and Pillow. I added the required features to the sample code.

![Screenshot](screenshot.png)

## REQUIREMENTS COMPLETED

- Bigger brush range
- Undo button
- Filled shapes
- Extra shape tool (triangle)
- Confirm before clearing
- Quick colors

---

### Bigger brush range

So, what I did here, ma'am, was change the brush size slider. Originally, the maximum brush size was only 30.

Original code:

```python
size_slider = tk.Scale(toolbar, from_=1, to=30, ...
```

I changed `to=30` to `to=100`.

I also noticed that with a big brush the saved image did not look like the canvas, because Pillow lines have flat ends. So I added a circle at the end of each line in Pillow to make it round like the canvas.

### Undo button

I made a list called `undo_stack`. Before every drawing action, I save a copy of the image in the list. When Undo is clicked, the last copy is taken out and shown on the canvas again. It works for strokes and shapes.

```python
image = undo_stack.pop()
draw = ImageDraw.Draw(image)
refresh_canvas()
```

### Filled shapes

I added a "Fill shapes" checkbox. If it is checked, the rectangle, oval and triangle are filled with the current color.

Original code:

```python
draw.rectangle((start_x, start_y, event.x, event.y),
               outline=current_color, width=brush_size)
```

I added `fill=` to this (and to the preview on the canvas too).

### Extra shape tool (Triangle)

I added a Triangle button. It shows a preview while dragging using `create_polygon`, and when the mouse is released it is saved in the image using `draw.polygon`.

### Confirm before clearing

Original code:

```python
def clear_canvas():
    global image, draw, preview_shape
    image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
```

I added a Yes/No question at the start of the function. If the answer is No, it stops and nothing is cleared.

```python
if not messagebox.askyesno("Clear canvas", "Are you sure you want to clear the canvas?"):
    return
```

### Quick colors

I added six color buttons: black, red, blue, green, yellow and purple. Clicking one changes the drawing color right away. I used a for loop so I did not have to write six buttons.

---

Other things I changed: a single click now makes a dot, and I fixed the error when a rectangle is dragged to the left or up.
