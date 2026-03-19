import tkinter as tk
from tkinter import messagebox, simpledialog
import random

class DiskSchedulingLabApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Com Org Disk Scheduling Lab")
        self.root.geometry("1100x800")
        self.root.config(bg="#1E1E1E") # Dark background for the tablet frame

        # Configuration
        self.max_track = 199
        # แก้ชื่อให้ถูกต้องตามหลักวิชาการ (ไม่วิ่งชนขอบ 199 = LOOK)
        self.algorithms = ["FIFO", "SSTF", "scan (Up)", "C-scan (Up)"]
        self.cell_width = 30
        self.cell_height = 25
        self.start_x = 100
        self.start_y = 120
        
        # State
        self.head = 0
        self.prev_head = 0
        self.requests = []
        self.current_step = 0
        self.total_movement = 0
        self.algo = ""

        # UI Layout
        self.init_note_canvas()
        self.init_control_panel()
        
        # Start new problem
        self.generate_new_problem()

    def init_note_canvas(self):
        # Frame for the canvas
        canvas_frame = tk.Frame(self.root, bg="#2A2D34", bd=5, relief="raised")
        canvas_frame.place(relx=0.5, rely=0.35, anchor="center")

        self.canvas = tk.Canvas(canvas_frame, width=950, height=450, bg="#FBFDF4")
        self.canvas.pack()

        # Draw grid and static text
        # Title (Handwritten style)
        self.canvas.create_text(475, 40, text="Disk Scheduling - Click Your Sequence", font=("Arial", 28, "bold"), fill="black")
        
        # Labels
        self.canvas.create_text(90, 80, text="Cylinder #", font=("Arial", 16, "bold"), fill="black", anchor="w")
        
        # Cylinder timeline
        for i, val in enumerate(range(0, 201, 10)):
            x_pos = self.val_to_x(val)
            self.canvas.create_text(x_pos, 80, text=str(val), font=("Arial", 11), fill="black")
            if i % 2 == 0:
                self.canvas.create_line(x_pos, 90, x_pos, 100, fill="black", width=2)
            else:
                self.canvas.create_line(x_pos, 90, x_pos, 96, fill="black")

        self.canvas.create_line(self.val_to_x(0), 90, self.val_to_x(200), 90, fill="black", width=2)
        
        # Step labels
        for step in range(1, 11):
            y_pos = self.start_y + (step-1) * 35 + 15
            self.canvas.create_text(90, y_pos, text=f"Step {step}", font=("Arial", 16, "bold"), fill="black", anchor="w")

        # Head indicator (movable point)
        self.head_point = self.canvas.create_oval(0, 0, 0, 0, fill="black", state="hidden")
        self.head_text = self.canvas.create_text(0, 0, text="0", font=("Arial", 10, "bold"), fill="black", state="hidden")

    def init_control_panel(self):
        # Panel below the canvas
        ctrl_frame = tk.Frame(self.root, bg="#1E1E1E", padx=20,pady=20)
        ctrl_frame.pack(side="bottom", fill="x", pady=10)

        # Cylinder Buttons Palette (Left)
        buttons_frame = tk.Frame(ctrl_frame, bg="#1E1E1E")
        buttons_frame.pack(side="left", padx=20)

        self.cyl_buttons = []
        for row in range(10): # 10 rows
            for col in range(20): # 20 columns = 200 cylinders
                cyl_val = row * 20 + col
                btn = tk.Button(buttons_frame, text=str(cyl_val), font=("Arial", 8), width=3,
                                bg="#F0F0F0", fg="black", bd=1, relief="flat",
                                command=lambda v=cyl_val: self.check_cylinder_click(v))
                btn.grid(row=row, column=col, padx=1, pady=1)
                self.cyl_buttons.append(btn)

        # Problem Data Table (Right, styled like image)
        table_frame = tk.Frame(ctrl_frame, bg="#333333", padx=10,pady=10, relief="solid", bd=1)
        table_frame.pack(side="right", padx=20, expand=True)

        tk.Label(table_frame, text="Problem Data", font=("Arial", 12, "bold"), bg="#333333", fg="white").grid(row=0, column=0, columnspan=2, pady=5)
        
        tk.Label(table_frame, text="Algorithm", font=("Arial", 10), bg="#333333", fg="#AAAAAA").grid(row=1, column=0, sticky="w")
        self.algo_val_label = tk.Label(table_frame, text="---", font=("Arial", 10, "bold"), bg="#333333", fg="white")
        self.algo_val_label.grid(row=1, column=1, sticky="w", padx=10)

        tk.Label(table_frame, text="Requests (Unvisited)", font=("Arial", 10), bg="#333333", fg="#AAAAAA").grid(row=2, column=0, sticky="w")
        self.reqs_val_label = tk.Label(table_frame, text="---", font=("Arial", 10), bg="#333333", fg="white", wraplength=150)
        self.reqs_val_label.grid(row=2, column=1, sticky="w", padx=10)

        tk.Label(table_frame, text="Current Head", font=("Arial", 10), bg="#333333", fg="#AAAAAA").grid(row=3, column=0, sticky="w")
        self.head_val_label = tk.Label(table_frame, text="---", font=("Arial", 10, "bold"), bg="#333333", fg="white")
        self.head_val_label.grid(row=3, column=1, sticky="w", padx=10)
        
        tk.Label(table_frame, text="Total Head Movement", font=("Arial", 10), bg="#333333", fg="#AAAAAA").grid(row=4, column=0, sticky="w")
        self.mvmt_val_label = tk.Label(table_frame, text="0", font=("Arial", 12, "bold"), bg="#333333", fg="#32CD32")
        self.mvmt_val_label.grid(row=4, column=1, sticky="w", padx=10)

        # New Problem Button
        tk.Button(ctrl_frame, text="New Problem", font=("Arial", 10), bg="#444444", fg="white", command=self.generate_new_problem).pack(side="right", padx=10)

    def generate_new_problem(self):
        # Reset state
        self.canvas.delete("dynamic") # Remove old paths
        self.head = random.randint(30, 80) # Start in the middle range for visualization
        self.prev_head = self.head
        self.requests = random.sample(range(5, self.max_track), 6) # 6 requests for visual path
        self.current_step = 0
        self.total_movement = 0
        self.algo = random.choice(self.algorithms)
        
        # Reset button styles
        for btn in self.cyl_buttons: btn.config(bg="#F0F0F0", fg="black")

        # Update UI text
        self.algo_val_label.config(text=self.algo)
        self.update_reqs_label()
        self.head_val_label.config(text=str(self.head))
        self.mvmt_val_label.config(text="0")
        
        # Set initial head on the visual timeline
        self.update_head_visual()

    def update_reqs_label(self):
        # แสดงผลตามลำดับคิว (Arrival Order) จริงๆ เพื่อให้เล่น FIFO ได้
        self.reqs_val_label.config(text=", ".join(map(str, self.requests)))
    
        # ปรับแก้ให้ข้อความตัดบรรทัดได้ดีขึ้น เผื่อคิวยาว
        self.reqs_val_label.config(wraplength=200)

    def update_head_visual(self):
        # Clear old markings
        self.canvas.delete("head_mark")
        x_head = self.val_to_x(self.head)
        # Draw a hand-drawn circle at current head position on the timeline
        self.canvas.create_oval(x_head-10, 80, x_head+10, 100, outline="black", width=2, tags="head_mark")

    def val_to_x(self, val):
        # Linear map: value (0-200) to pixel x-coord
        return 140 + val * 4 # Map 0 to 140, 200 to 140 + 800

    def val_to_y(self, step):
        # แก้ไขให้กราฟวาดตรงบรรทัดพอดี (ลบ 1 ออกจาก step)
        return self.start_y + (step - 1) * 35

    def check_cylinder_click(self, clicked_val):
        if not self.requests: return # Game finished or not started
        
        # Determine the correct next step based on the algo
        expected_val = self.get_expected_next()

        if clicked_val == expected_val:
            # --- ส่วนฟีเจอร์ใหม่: ถามระยะทาง ---
            correct_movement = abs(clicked_val - self.prev_head)
            
            # เด้งหน้าต่างให้ผู้เล่นกรอกเลขระยะทาง
            user_input = simpledialog.askinteger(
                "คำนวณ Tracks Traversed", 
                f"เลือก Cylinder ถูกต้อง!\n\nจากตำแหน่ง {self.prev_head} ไปยัง {clicked_val}\nหัวอ่านเคลื่อนที่ไปกี่ Tracks?",
                parent=self.root
            )
            
            # ถ้ากดยกเลิกป๊อปอัป ให้หยุดการทำงาน
            if user_input is None:
                return 

            # ตรวจสอบว่ากรอกระยะทางถูกไหม
            if user_input != correct_movement:
                messagebox.showerror("คำนวณผิด", f"ระยะทางยังไม่ถูกต้องครับ ลองคิดใหม่นะ!\n(Hint: ระยะห่างระหว่าง {self.prev_head} กับ {clicked_val})")
                return # กรอกผิด ไม่ให้เดินหน้าต่อ
            # -------------------------------

            # Correct Position and Correct Distance!
            self.current_step += 1
            self.total_movement += correct_movement
            self.requests.remove(clicked_val)
            
            # Draw the movement path on the canvas like in the image
            self.draw_movement_path(self.prev_head, clicked_val, self.current_step)

            # Update head position
            self.prev_head = clicked_val
            self.head = clicked_val
            
            # Update data table
            self.update_reqs_label()
            self.head_val_label.config(text=str(self.head))
            self.mvmt_val_label.config(text=str(self.total_movement))
            self.update_head_visual()

            # Check if game finished
            if not self.requests:
                messagebox.showinfo("Done!", f"🎉 เยี่ยมมาก! คำนวณถูกต้องทั้งหมด\nTotal Head Movement คือ {self.total_movement}")

        else:
            # Incorrect! Visual feedback on the button and canvas
            btn_idx = clicked_val
            self.cyl_buttons[btn_idx].config(bg="#FFCCCC") # Flash red
            # Clear head markings and put a red X to show a mistake
            self.canvas.delete("head_mark")
            x_head = self.val_to_x(self.head)
            self.canvas.create_text(x_head, 90, text="❌", font=("Arial", 16), fill="red", tags="head_mark")
            self.root.after(300, lambda: self.update_head_visual()) # Flash red X, then revert
            
            self.root.bell() # Optional: small sound

    def draw_movement_path(self, from_val, to_val, step):
        # Drawing like in the provided image (Gantt-like sequence with X's inside)
        
        # Position mapping
        x1 = self.val_to_x(from_val)
        x2 = self.val_to_x(to_val)
        y_center = self.val_to_y(step) + 15
        
        path_tag = "dynamic"
        
        # Step label text
        text_x = self.val_to_x(max(from_val, to_val)) + 15
        self.canvas.create_text(text_x, y_center, text=str(to_val), font=("Arial", 10), fill="black", anchor="w", tags=path_tag)
        
        # Draw the Gantt bar
        y_top = y_center - 10
        y_bottom = y_center + 10
        
        # Box from-to
        self.canvas.create_rectangle(x1, y_top, x2, y_bottom, fill="white", outline="black", tags=path_tag)
        
        # Internal stylized markings (like X's in the image)
        gap = 10
        cur_x = min(x1, x2) + 5
        while cur_x < max(x1, x2) - 5:
            # Small X mark
            self.canvas.create_line(cur_x, y_top+5, cur_x+gap, y_bottom-5, fill="black", tags=path_tag)
            self.canvas.create_line(cur_x, y_bottom-5, cur_x+gap, y_top+5, fill="black", tags=path_tag)
            cur_x += gap + 5

        # Small end circle (mark as visited)
        self.canvas.create_oval(x2-5, y_center-5, x2+5, y_center+5, fill="black", tags=path_tag)
        
        # Small green check (visual confirmation)
        check_x = self.val_to_x(min(from_val, to_val)) - 20
        self.canvas.create_text(check_x, y_center, text="✓", font=("Arial", 20), fill="#32CD32", tags=path_tag)

    def get_expected_next(self):
        current_pos = self.prev_head
        # แปลงชื่อตัวพิมพ์เล็ก-ใหญ่ให้เป็นพิมพ์เล็กทั้งหมดก่อนเช็ค เพื่อป้องกันบั๊ก
        algo_check = self.algo.lower()
        
        if algo_check == "fifo":
            return self.requests[0] # The list is maintained as unvisited requests in order
        
        elif algo_check == "sstf":
            return min(self.requests, key=lambda x: abs(x - current_pos))
        
        elif algo_check == "scan (up)":
            bigger = [r for r in self.requests if r >= current_pos]
            if bigger:
                return min(bigger)
            else:
                return max(self.requests) # Reverse direction

        elif algo_check == "c-scan (up)":
            bigger = [r for r in self.requests if r >= current_pos]
            if bigger:
                return min(bigger)
            else:
                return min(self.requests) # Jump back to 0-end and find min

        return -1 # Should not happen

if __name__ == "__main__":
    root = tk.Tk()
    app = DiskSchedulingLabApp(root)
    root.mainloop()