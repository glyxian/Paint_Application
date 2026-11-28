import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk

PEACH_BG = "#FFE8D6"       
PEACH_PANEL = "#FFD7BA"    
PEACH_BUTTON = "#FFBE98"  
PEACH_HOVER = "#FFA877"    
TEXT_COLOR = "#5C3D2E"     
FONT_MAIN = ("Arial", 10, "bold")

QUICK_COLORS = ["#000000", "#FF0000", "#0000FF", "#008000", "#FFFF00", "#800080"]

CANVAS_WIDTH = 900
CANVAS_HEIGHT = 550
MAX_UNDO = 30   

root = tk.Tk()
root.title("My Paint Application")
root.geometry("1000x760")
root.configure(bg=PEACH_BG)

canvas_frame = tk.Frame(root, bg=PEACH_BUTTON, padx=4, pady=4)
canvas_frame.pack(padx=20, pady=15)

canvas = tk.Canvas(canvas_frame, width=CANVAS_WIDTH, height=CANVAS_HEIGHT,
                   bg="white", cursor="cross", highlightthickness=0)
canvas.pack()

image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
draw = ImageDraw.Draw(image)
canvas_image = None

current_color = "#000000"
brush_size = 5
tool = "brush"
start_x = start_y = None
last_x = last_y = None
preview_shape = None
undo_stack = []                      
fill_shapes = tk.BooleanVar(value=False)  


def save_state():
    """Keep a copy of the image before something changes, so undo can go back to it."""
    undo_stack.append(image.copy())
    if len(undo_stack) > MAX_UNDO:
        undo_stack.pop(0)

def get_fill():
    """Return the fill color if the checkbox is ticked, otherwise None."""
    if fill_shapes.get():
        return current_color
    return None

def fix_box(x0, y0, x1, y1):
    """Pillow crashes if the rectangle is dragged up or to the left,
    so this puts the corners in the right order."""
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

def triangle_points(x0, y0, x1, y1):
    """Three corners of a triangle inside the dragged box."""
    return [((x0 + x1) / 2, y0), (x1, y1), (x0, y1)]

def draw_dot(x, y, color):
    """Round dot on both the canvas and the Pillow image.
    Used for a single click and to round off the brush strokes."""
    r = brush_size / 2
    canvas.create_oval(x - r, y - r, x + r, y + r, fill=color, outline=color)
    draw.ellipse((x - r, y - r, x + r, y + r), fill=color)


def choose_color():
    """Open the color chooser and update the drawing color."""
    global current_color, tool
    selected = colorchooser.askcolor(title="Choose a color")
    if selected[1] is not None:
        current_color = selected[1]
        tool = "brush"
        color_button.config(bg=current_color)

def set_quick_color(color):
    """(new) One click color from the quick color buttons."""
    global current_color, tool
    current_color = color
    if tool == "eraser":
        tool = "brush"    
    color_button.config(bg=current_color)

def set_tool(selected_tool):
    """Change the active drawing tool."""
    global tool
    tool = selected_tool

def change_brush_size(value):
    """Update the brush size using the slider."""
    global brush_size
    brush_size = int(float(value))


def start_drawing(event):
    """Remember the mouse position when drawing starts."""
    global last_x, last_y, start_x, start_y
    save_state()   
    last_x, last_y = event.x, event.y
    start_x, start_y = event.x, event.y
    if tool in ("brush", "eraser"):
      
        color = "white" if tool == "eraser" else current_color
        draw_dot(event.x, event.y, color)

def draw_motion(event):
    """Draw while the left mouse button is held."""
    global last_x, last_y
    color = "white" if tool == "eraser" else current_color
    if tool in ("brush", "eraser"):
       
        canvas.create_line(last_x, last_y, event.x, event.y,
                           fill=color, width=brush_size,
                           capstyle=tk.ROUND, smooth=True)
       
        draw.line((last_x, last_y, event.x, event.y),
                  fill=color, width=brush_size)

        r = brush_size / 2
        draw.ellipse((event.x - r, event.y - r, event.x + r, event.y + r),
                     fill=color)
        last_x, last_y = event.x, event.y
    else:
        preview_shape_drawing(event)


def preview_shape_drawing(event):
    """Show a temporary shape while the mouse is dragged."""
    global preview_shape
    if preview_shape is not None:
        canvas.delete(preview_shape)
    fill = get_fill() or ""    
    if tool == "line":
        preview_shape = canvas.create_line(
            start_x, start_y, event.x, event.y,
            fill=current_color, width=brush_size)
    elif tool == "rectangle":
        preview_shape = canvas.create_rectangle(
            start_x, start_y, event.x, event.y,
            outline=current_color, fill=fill, width=brush_size)
    elif tool == "oval":
        preview_shape = canvas.create_oval(
            start_x, start_y, event.x, event.y,
            outline=current_color, fill=fill, width=brush_size)
    elif tool == "triangle":    # (new)
        points = triangle_points(start_x, start_y, event.x, event.y)
        preview_shape = canvas.create_polygon(
            points, outline=current_color, fill=fill, width=brush_size)

def finish_drawing(event):
    """Store the selected shape in the Pillow image."""
    global preview_shape
    if start_x is None:
        return
    fill = get_fill()
    x0, y0, x1, y1 = fix_box(start_x, start_y, event.x, event.y)
    if tool == "line":
        draw.line((start_x, start_y, event.x, event.y),
                  fill=current_color, width=brush_size)
    elif tool == "rectangle":
        draw.rectangle((x0, y0, x1, y1), outline=current_color,
                       fill=fill, width=brush_size)
    elif tool == "oval":
        draw.ellipse((x0, y0, x1, y1), outline=current_color,
                     fill=fill, width=brush_size)
    elif tool == "triangle":   
        points = triangle_points(start_x, start_y, event.x, event.y)
        draw.polygon(points, outline=current_color, fill=fill, width=brush_size)
    if tool in ("line", "rectangle", "oval", "triangle"):
        preview_shape = None
        refresh_canvas()


def refresh_canvas():
    """Display the current Pillow image on the Tkinter canvas."""
    global canvas_image
    canvas.delete("all")
    canvas_image = ImageTk.PhotoImage(image)
    canvas.create_image(0, 0, anchor="nw", image=canvas_image)

def undo(event=None):
    """(new) Go back one step. Works for strokes, shapes, clear and open."""
    global image, draw, preview_shape
    if not undo_stack:
        return
    image = undo_stack.pop()
    draw = ImageDraw.Draw(image)
    preview_shape = None
    refresh_canvas()

def clear_canvas():
    """Replace the current drawing with a blank white image."""
    global image, draw, preview_shape

    answer = messagebox.askyesno("Clear canvas",
                                 "Are you sure you want to clear the canvas?")
    if not answer:
        return
    save_state()    
    image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
    draw = ImageDraw.Draw(image)
    preview_shape = None
    refresh_canvas()



def open_image():
    """Open an image and display it on the canvas."""
    global image, draw
    file_path = filedialog.askopenfilename(
        filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
    if file_path:
        try:
            opened_image = Image.open(file_path).convert("RGB")
            opened_image = opened_image.resize((CANVAS_WIDTH, CANVAS_HEIGHT))
            save_state()   
            image = opened_image
            draw = ImageDraw.Draw(image)
            refresh_canvas()
        except Exception as error:
            messagebox.showerror("Error", f"Could not open image:\n{error}")

def save_image():
    """Save the current drawing as an image file."""
    file_path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG Image", "*.png"),
                   ("JPEG Image", "*.jpg"),
                   ("Bitmap Image", "*.bmp")])
    if file_path:
        try:
            image.save(file_path)
            messagebox.showinfo("Saved", "Your drawing has been saved!")
        except Exception as error:
            messagebox.showerror("Error", f"Could not save image:\n{error}")


# 10. TOOLBAR
def make_button(parent, text, command):
    """Create one peach button so we do not repeat the styling."""
    return tk.Button(parent, text=text, command=command,
                     bg=PEACH_BUTTON, fg=TEXT_COLOR,
                     activebackground=PEACH_HOVER, activeforeground=TEXT_COLOR,
                     font=FONT_MAIN, relief="flat", padx=10, pady=4,
                     cursor="hand2")

toolbar = tk.Frame(root, bg=PEACH_PANEL, padx=10, pady=8)
toolbar.pack(pady=(5, 0))

color_button = make_button(toolbar, "Choose Color", choose_color)
color_button.pack(side="left", padx=4)

make_button(toolbar, "Brush",
            lambda: set_tool("brush")).pack(side="left", padx=4)
make_button(toolbar, "Eraser",
            lambda: set_tool("eraser")).pack(side="left", padx=4)
make_button(toolbar, "Line",
            lambda: set_tool("line")).pack(side="left", padx=4)
make_button(toolbar, "Rectangle",
            lambda: set_tool("rectangle")).pack(side="left", padx=4)
make_button(toolbar, "Oval",
            lambda: set_tool("oval")).pack(side="left", padx=4)
make_button(toolbar, "Triangle",    # (new)
            lambda: set_tool("triangle")).pack(side="left", padx=4)

tk.Checkbutton(toolbar, text="Fill shapes", variable=fill_shapes,
               bg=PEACH_PANEL, fg=TEXT_COLOR, font=FONT_MAIN,
               activebackground=PEACH_PANEL, activeforeground=TEXT_COLOR,
               selectcolor=PEACH_BUTTON).pack(side="left", padx=(10, 4))

toolbar2 = tk.Frame(root, bg=PEACH_PANEL, padx=10, pady=8)
toolbar2.pack(pady=(0, 5))

for c in QUICK_COLORS:
    tk.Button(toolbar2, bg=c, activebackground=c, width=3, relief="flat",
              cursor="hand2",
              command=lambda color=c: set_quick_color(color)
              ).pack(side="left", padx=3)

tk.Label(toolbar2, text="Brush Size:", bg=PEACH_PANEL,
         fg=TEXT_COLOR, font=FONT_MAIN).pack(side="left", padx=(15, 3))

size_slider = tk.Scale(toolbar2, from_=1, to=100, orient="horizontal",
                       command=change_brush_size, length=150,
                       bg=PEACH_PANEL, fg=TEXT_COLOR,
                       troughcolor=PEACH_BUTTON, highlightthickness=0)
size_slider.set(5)
size_slider.pack(side="left", padx=3)

make_button(toolbar2, "Undo", undo).pack(side="left", padx=4)    # (new)
make_button(toolbar2, "Clear", clear_canvas).pack(side="left", padx=4)
make_button(toolbar2, "Open", open_image).pack(side="left", padx=4)
make_button(toolbar2, "Save", save_image).pack(side="left", padx=4)


# 11. CONNECT MOUSE EVENTS
canvas.bind("<Button-1>", start_drawing)
canvas.bind("<B1-Motion>", draw_motion)
canvas.bind("<ButtonRelease-1>", finish_drawing)
root.bind("<Control-z>", undo)    

root.mainloop()