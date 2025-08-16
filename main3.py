import tkinter as tk
from tkinter import messagebox

# --- Algorithm Implementation ---
def naive_search_steps(text, pattern):
    """
    A generator function that yields each step of the Naive String Search algorithm.
    This allows for step-by-step visualization.

    Args:
        text (str): The main text to search within.
        pattern (str): The pattern to search for.

    Yields:
        dict: A dictionary containing the state of the search at each step,
              including the shift amount, comparison index, and match status.
    """
    n = len(text)
    m = len(pattern)
    found_indices_list = []

    if m == 0:
        return
    if n < m:
        return

    # Slide the pattern one by one
    for i in range(n - m + 1):
        # For the current index i, check for pattern match
        for j in range(m):
            # Yield the state *before* the comparison
            yield {
                'text_idx': i + j,
                'pattern_idx': j,
                'shift': i,
                'match': None, # Indicates we are about to compare
                'found_indices': []
            }

            if text[i + j] != pattern[j]:
                # Mismatch found, yield the result and break inner loop
                yield {
                    'text_idx': i + j,
                    'pattern_idx': j,
                    'shift': i,
                    'match': False, # Mismatch
                    'found_indices': []
                }
                break  # Break from the inner loop (j)
        else:
            # This 'else' block executes if the inner loop (j) completed without a 'break'.
            # This means a full pattern match was found.
            found_indices_list.append(i)
            yield {
                'text_idx': i + m - 1,
                'pattern_idx': m - 1,
                'shift': i,
                'match': True, # Full match
                'found_indices': [i]
            }


# --- GUI Application Class ---
class StringSearchVisualizer:
    def __init__(self, master):
        """
        Initializes the main application window and its widgets.
        """
        self.master = master
        self.master.title("Naive String Search Visualizer")
        self.master.geometry("900x500")
        self.master.configure(bg="#2c3e50")

        # --- State Variables ---
        self.search_generator = None
        self.found_indices = []
        self.text = ""
        self.pattern = ""

        # --- UI Configuration ---
        self.char_box_size = 40
        self.char_box_padding = 10
        self.y_text = 150
        self.y_pattern = 250
        self.font = ("Consolas", 14, "bold")

        # Colors
        self.color_default = "#ecf0f1"
        self.color_text_bg = "#34495e"
        self.color_comparing = "#f1c40f" # Yellow
        self.color_match = "#2ecc71"     # Green
        self.color_mismatch = "#e74c3c"  # Red
        self.color_found = "#3498db"     # Blue

        # --- Widgets ---
        self._create_widgets()

    def _create_widgets(self):
        """
        Creates and packs all the GUI widgets.
        """
        # --- Top Frame for Inputs ---
        top_frame = tk.Frame(self.master, bg="#2c3e50")
        top_frame.pack(pady=20, padx=20, fill="x")

        tk.Label(top_frame, text="Text:", fg="white", bg="#2c3e50", font=self.font).pack(side="left")
        self.text_entry = tk.Entry(top_frame, width=40, font=self.font, bg="#34495e", fg="white", insertbackground="white")
        self.text_entry.pack(side="left", padx=10, expand=True, fill="x")
        self.text_entry.insert(0, "AABAACAADAABAABA")

        tk.Label(top_frame, text="Pattern:", fg="white", bg="#2c3e50", font=self.font).pack(side="left", padx=(20, 0))
        self.pattern_entry = tk.Entry(top_frame, width=20, font=self.font, bg="#34495e", fg="white", insertbackground="white")
        self.pattern_entry.pack(side="left", padx=10)
        self.pattern_entry.insert(0, "AABA")

        # --- Middle Frame for Controls ---
        control_frame = tk.Frame(self.master, bg="#2c3e50")
        control_frame.pack(pady=10)

        self.search_button = tk.Button(control_frame, text="Start Search", command=self.start_search, font=self.font, bg="#2980b9", fg="white", relief="flat", padx=10)
        self.search_button.pack(side="left", padx=5)

        self.next_step_button = tk.Button(control_frame, text="Next Step", command=self.next_step, state="disabled", font=self.font, bg="#8e44ad", fg="white", relief="flat", padx=10)
        self.next_step_button.pack(side="left", padx=5)

        self.reset_button = tk.Button(control_frame, text="Reset", command=self.reset, font=self.font, bg="#c0392b", fg="white", relief="flat", padx=10)
        self.reset_button.pack(side="left", padx=5)

        # --- Canvas for Visualization ---
        self.canvas = tk.Canvas(self.master, bg=self.color_text_bg, highlightthickness=0)
        self.canvas.pack(pady=20, padx=20, fill="both", expand=True)

        # --- Bottom Frame for Status ---
        status_frame = tk.Frame(self.master, bg="#2c3e50")
        status_frame.pack(pady=10, fill="x")
        self.status_label = tk.Label(status_frame, text="Enter text and pattern, then press 'Start Search'", fg="white", bg="#2c3e50", font=("Consolas", 12))
        self.status_label.pack()

    def draw_initial_state(self):
        """
        Draws the text and pattern on the canvas based on the entry fields.
        """
        self.canvas.delete("all")
        self.text = self.text_entry.get()
        self.pattern = self.pattern_entry.get()

        if not self.text or not self.pattern:
            messagebox.showerror("Error", "Text and Pattern cannot be empty.")
            return

        # Calculate start_x based on the main text to align everything
        total_width = len(self.text) * (self.char_box_size + self.char_box_padding) - self.char_box_padding
        start_x = (self.canvas.winfo_width() - total_width) / 2
        if start_x < 20: start_x = 20 # Add a margin if text is too long for the canvas

        self.draw_string(self.text, self.y_text, "text_char", start_x)
        self.draw_string(self.pattern, self.y_pattern, "pattern_char", start_x, shift=0)
        self.status_label.config(text="Ready. Press 'Next Step' to begin comparison.")

    def draw_string(self, s, y, tag_prefix, start_x, shift=0):
        """
        Helper function to draw a string on the canvas.

        Args:
            s (str): The string to draw.
            y (int): The Y-coordinate for the top of the character boxes.
            tag_prefix (str): A prefix for the tags of the canvas items.
            start_x (int): The starting X-coordinate for the entire text block.
            shift (int, optional): The horizontal shift in characters, relative to start_x. Defaults to 0.
        """
        for i, char in enumerate(s):
            # The character's position is calculated relative to the common start_x and the current shift
            x0 = start_x + (i + shift) * (self.char_box_size + self.char_box_padding)
            y0 = y
            x1 = x0 + self.char_box_size
            y1 = y0 + self.char_box_size

            # Create tags for easy identification
            rect_tag = f"{tag_prefix}_rect_{i}"
            text_tag = f"{tag_prefix}_text_{i}"

            self.canvas.create_rectangle(x0, y0, x1, y1, fill=self.color_default, outline="", tags=rect_tag)
            self.canvas.create_text((x0 + x1) / 2, (y0 + y1) / 2, text=char, font=self.font, fill=self.color_text_bg, tags=text_tag)

            # Draw index labels for the pattern's characters
            self.canvas.create_text((x0+x1)/2, y0 - 10, text=str(i), fill="white", font=("Consolas", 10))
            # Draw absolute index labels for the text's characters
            if tag_prefix == "text_char":
                 self.canvas.create_text((x0+x1)/2, y1 + 10, text=str(i), fill="white", font=("Consolas", 10))


    def start_search(self):
        """
        Initializes the search process.
        """
        self.text = self.text_entry.get()
        self.pattern = self.pattern_entry.get()

        if len(self.pattern) > len(self.text):
            messagebox.showerror("Error", "Pattern cannot be longer than the text.")
            return

        self.found_indices = []
        self.draw_initial_state()
        self.search_generator = naive_search_steps(self.text, self.pattern)

        self.search_button.config(state="disabled")
        self.next_step_button.config(state="normal")
        self.text_entry.config(state="disabled")
        self.pattern_entry.config(state="disabled")

    def next_step(self):
        """
        Executes the next step of the algorithm from the generator.
        """
        try:
            step = next(self.search_generator)
            self.update_canvas(step)
        except StopIteration:
            self.status_label.config(text=f"Search complete. Found at indices: {self.found_indices if self.found_indices else 'None'}")
            self.next_step_button.config(state="disabled")
            messagebox.showinfo("Finished", f"Search complete!\nPattern found at indices: {self.found_indices}")


    def update_canvas(self, step):
        """
        Updates the canvas colors and status based on the current algorithm step.
        """
        # 1. Clear canvas and calculate the base starting position for the text
        self.canvas.delete("all")
        total_width = len(self.text) * (self.char_box_size + self.char_box_padding) - self.char_box_padding
        start_x = (self.canvas.winfo_width() - total_width) / 2
        if start_x < 20: start_x = 20 # Add a margin if text is too long

        # 2. Draw text and the shifted pattern relative to the same start_x
        self.draw_string(self.text, self.y_text, "text_char", start_x)
        self.draw_string(self.pattern, self.y_pattern, "pattern_char", start_x, shift=step['shift'])

        # 3. Highlight previously found matches in the text
        for idx in self.found_indices:
            for i in range(len(self.pattern)):
                self.canvas.itemconfig(f"text_char_rect_{idx + i}", fill=self.color_found)

        # 4. Update status and colors for the current comparison step
        shift = step['shift']
        text_idx = step['text_idx']
        pattern_idx = step['pattern_idx']
        match_status = step['match']

        status_text = f"Shifting pattern by {shift}. Comparing pattern[{pattern_idx}] with text[{text_idx}]."
        self.status_label.config(text=status_text)

        # Highlight characters being compared
        text_rect_tag = f"text_char_rect_{text_idx}"
        pattern_rect_tag = f"pattern_char_rect_{pattern_idx}"

        if match_status is None: # Just comparing
            self.canvas.itemconfig(text_rect_tag, fill=self.color_comparing)
            self.canvas.itemconfig(pattern_rect_tag, fill=self.color_comparing)

        elif match_status is False: # Mismatch
            self.canvas.itemconfig(text_rect_tag, fill=self.color_mismatch)
            self.canvas.itemconfig(pattern_rect_tag, fill=self.color_mismatch)
            self.status_label.config(text=f"Mismatch at text[{text_idx}] and pattern[{pattern_idx}]. Shifting pattern.")

        elif match_status is True: # Full match found
            # Add the new found index to our list
            self.found_indices.extend(step['found_indices'])
            found_idx = step['found_indices'][0]
            # Color the newly found match in green
            for i in range(len(self.pattern)):
                self.canvas.itemconfig(f"text_char_rect_{found_idx + i}", fill=self.color_match)
                self.canvas.itemconfig(f"pattern_char_rect_{i}", fill=self.color_match)
            self.status_label.config(text=f"Pattern found at index {found_idx}! Press 'Next Step' to continue search.")


    def reset(self):
        """
        Resets the application to its initial state.
        """
        self.canvas.delete("all")
        self.search_generator = None
        self.found_indices = []
        self.text = ""
        self.pattern = ""

        self.text_entry.config(state="normal")
        self.pattern_entry.config(state="normal")
        self.search_button.config(state="normal")
        self.next_step_button.config(state="disabled")

        self.status_label.config(text="Enter text and pattern, then press 'Start Search'")
        # Redraw the initial (empty) state after resetting
        self.master.after(50, self.draw_initial_state)


if __name__ == "__main__":
    root = tk.Tk()
    app = StringSearchVisualizer(root)
    # This is a fallback for when the window size isn't immediately available.
    # It schedules the initial drawing after the main loop has started and processed events.
    root.after(100, app.draw_initial_state)
    root.mainloop()
