import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import shutil
from datetime import datetime
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.font_manager as fm

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun', 'KaiTi', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class FileProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("文件处理工具")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)
        
        self.current_files = []
        self.log_file = "file_processor.log"
        
        self.create_menu()
        self.create_toolbar()
        self.create_main_layout()
        self.create_statusbar()
        
        self.log("应用程序启动")
    
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="打开文件", command=self.open_files)
        file_menu.add_command(label="打开文件夹", command=self.open_folder)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)
    
    def create_toolbar(self):
        toolbar = ttk.Frame(self.root)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="打开文件", command=self.open_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="打开文件夹", command=self.open_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="批量重命名", command=self.rename_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="数据处理", command=self.process_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="数据可视化", command=self.visualize_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="删除选中", command=self.delete_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="清空列表", command=self.clear_list).pack(side=tk.LEFT, padx=5)
    
    def create_main_layout(self):
        main_paned = ttk.PanedWindow(self.root, orient=tk.VERTICAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        top_frame = ttk.Frame(main_paned)
        main_paned.add(top_frame, weight=3)
        
        columns = ("文件名", "类型", "大小", "路径", "修改时间")
        self.file_tree = ttk.Treeview(top_frame, columns=columns, show="headings", selectmode="extended")
        
        for col in columns:
            self.file_tree.heading(col, text=col)
            self.file_tree.column(col, width=150)
        
        scrollbar_y = ttk.Scrollbar(top_frame, orient=tk.VERTICAL, command=self.file_tree.yview)
        scrollbar_x = ttk.Scrollbar(top_frame, orient=tk.HORIZONTAL, command=self.file_tree.xview)
        self.file_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.file_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        bottom_frame = ttk.Frame(main_paned)
        main_paned.add(bottom_frame, weight=1)
        
        self.log_text = tk.Text(bottom_frame, height=10, wrap=tk.WORD)
        log_scrollbar = ttk.Scrollbar(bottom_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_statusbar(self):
        self.statusbar = ttk.Label(self.root, text="就绪", relief=tk.SUNKEN, anchor=tk.W)
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_entry)
    
    def update_status(self, message):
        self.statusbar.config(text=message)
    
    def open_files(self):
        files = filedialog.askopenfilenames(
            title="选择文件",
            filetypes=[
                ("所有文件", "*.*"),
                ("图片文件", "*.jpg;*.jpeg;*.png;*.gif;*.bmp;*.tiff"),
                ("视频文件", "*.mp4;*.avi;*.mov;*.mkv;*.flv;*.wmv"),
                ("文档文件", "*.doc;*.docx;*.pdf;*.txt;*.ppt;*.pptx"),
                ("表格文件", "*.csv;*.xls;*.xlsx"),
            ]
        )
        if files:
            for file_path in files:
                self.add_file_to_list(file_path)
            self.log(f"已添加 {len(files)} 个文件")
            self.update_status(f"已加载 {len(self.current_files)} 个文件")
    
    def open_folder(self):
        folder = filedialog.askdirectory(title="选择文件夹")
        if folder:
            count = 0
            for root_dir, _, files in os.walk(folder):
                for file_name in files:
                    file_path = os.path.join(root_dir, file_name)
                    self.add_file_to_list(file_path)
                    count += 1
            self.log(f"已从文件夹添加 {count} 个文件")
            self.update_status(f"已加载 {len(self.current_files)} 个文件")
    
    def add_file_to_list(self, file_path):
        if file_path in self.current_files:
            return
        
        self.current_files.append(file_path)
        
        file_name = os.path.basename(file_path)
        file_ext = os.path.splitext(file_name)[1].lower()
        file_size = self.format_file_size(os.path.getsize(file_path))
        mod_time = datetime.fromtimestamp(os.path.getmtime(file_path)).strftime("%Y-%m-%d %H:%M:%S")
        
        file_type = self.get_file_type(file_ext)
        
        self.file_tree.insert("", tk.END, values=(file_name, file_type, file_size, file_path, mod_time))
    
    def get_file_type(self, ext):
        image_exts = [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp"]
        video_exts = [".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv", ".m4v"]
        doc_exts = [".doc", ".docx", ".pdf", ".txt", ".ppt", ".pptx", ".odt"]
        table_exts = [".csv", ".xls", ".xlsx", ".ods"]
        
        if ext in image_exts:
            return "图片"
        elif ext in video_exts:
            return "视频"
        elif ext in doc_exts:
            return "文档"
        elif ext in table_exts:
            return "表格"
        else:
            return "其他"
    
    def format_file_size(self, size):
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.2f} {unit}"
            size /= 1024
        return f"{size:.2f} TB"
    
    def clear_list(self):
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
        self.current_files = []
        self.log("已清空文件列表")
        self.update_status("就绪")
    
    def get_selected_files(self):
        selected_items = self.file_tree.selection()
        selected_files = []
        for item in selected_items:
            values = self.file_tree.item(item, "values")
            if values and len(values) >= 4:
                selected_files.append(values[3])
        return selected_files
    
    def delete_selected(self):
        selected_files = self.get_selected_files()
        if not selected_files:
            messagebox.showwarning("警告", "请先选择要删除的文件")
            return
        
        if not messagebox.askyesno("确认删除", f"确定要删除选中的 {len(selected_files)} 个文件吗？\n此操作不可撤销！"):
            return
        
        success_count = 0
        fail_count = 0
        
        for file_path in selected_files:
            try:
                os.remove(file_path)
                self.log(f"已删除文件: {file_path}")
                success_count += 1
                
                for item in self.file_tree.get_children():
                    values = self.file_tree.item(item, "values")
                    if values and len(values) >= 4 and values[3] == file_path:
                        self.file_tree.delete(item)
                        self.current_files.remove(file_path)
                        break
            except Exception as e:
                self.log(f"删除文件失败: {file_path}, 错误: {str(e)}")
                fail_count += 1
        
        self.update_status(f"删除完成: 成功 {success_count}, 失败 {fail_count}")
        messagebox.showinfo("删除完成", f"成功删除 {success_count} 个文件\n失败 {fail_count} 个文件")
    
    def rename_files(self):
        selected_files = self.get_selected_files()
        
        if not selected_files:
            if not self.current_files:
                messagebox.showwarning("警告", "请先添加文件，然后选中要重命名的文件")
                return
            else:
                if not messagebox.askyesno("确认", "未选中任何文件，是否对所有已添加的文件进行重命名？"):
                    return
                selected_files = self.current_files.copy()
        
        self.rename_target_files = selected_files
        
        rename_window = tk.Toplevel(self.root)
        rename_window.title("批量重命名")
        rename_window.geometry("620x620")
        rename_window.minsize(620, 620)
        rename_window.resizable(True, True)
        
        rename_window.transient(self.root)
        rename_window.grab_set()
        
        main_frame = ttk.Frame(rename_window, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="批量重命名设置", font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 5))
        
        info_label = ttk.Label(main_frame, text=f"📁 已选择 {len(selected_files)} 个文件进行重命名", 
                                foreground="blue", font=("Arial", 10))
        info_label.pack(pady=(0, 10))
        
        file_list_frame = ttk.LabelFrame(main_frame, text="选中的文件（前10个）", padding=10)
        file_list_frame.pack(fill=tk.X, pady=5)
        
        file_listbox = tk.Listbox(file_list_frame, height=4, width=70)
        file_listbox.pack(fill=tk.X)
        
        for i, file_path in enumerate(selected_files[:10]):
            file_listbox.insert(tk.END, f"{i+1}. {os.path.basename(file_path)}")
        
        if len(selected_files) > 10:
            more_label = ttk.Label(file_list_frame, text=f"... 还有 {len(selected_files) - 10} 个文件", 
                                    foreground="gray")
            more_label.pack(anchor=tk.W)
        
        mode_frame = ttk.LabelFrame(main_frame, text="选择重命名模式", padding=10)
        mode_frame.pack(fill=tk.X, pady=5)
        
        self.rename_mode = tk.StringVar(value="prefix")
        
        mode_row1 = ttk.Frame(mode_frame)
        mode_row1.pack(fill=tk.X, pady=3)
        ttk.Radiobutton(mode_row1, text="添加前缀", variable=self.rename_mode, value="prefix").pack(side=tk.LEFT, padx=15)
        ttk.Radiobutton(mode_row1, text="添加后缀", variable=self.rename_mode, value="suffix").pack(side=tk.LEFT, padx=15)
        
        mode_row2 = ttk.Frame(mode_frame)
        mode_row2.pack(fill=tk.X, pady=3)
        ttk.Radiobutton(mode_row2, text="替换文本", variable=self.rename_mode, value="replace").pack(side=tk.LEFT, padx=15)
        ttk.Radiobutton(mode_row2, text="序列编号", variable=self.rename_mode, value="sequence").pack(side=tk.LEFT, padx=15)
        
        param_frame = ttk.LabelFrame(main_frame, text="参数设置", padding=10)
        param_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(param_frame, text="前缀/新名称:").grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        self.prefix_entry = ttk.Entry(param_frame, width=38)
        self.prefix_entry.grid(row=0, column=1, pady=5, padx=5)
        self.prefix_entry.insert(0, "new_")
        
        ttk.Label(param_frame, text="查找文本:").grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)
        self.find_entry = ttk.Entry(param_frame, width=38)
        self.find_entry.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(param_frame, text="替换为:").grid(row=2, column=0, sticky=tk.W, pady=5, padx=5)
        self.replace_entry = ttk.Entry(param_frame, width=38)
        self.replace_entry.grid(row=2, column=1, pady=5, padx=5)
        
        num_frame = ttk.Frame(param_frame)
        num_frame.grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        ttk.Label(num_frame, text="起始编号:").pack(side=tk.LEFT, padx=5)
        self.start_num = ttk.Spinbox(num_frame, from_=1, to=10000, width=8)
        self.start_num.pack(side=tk.LEFT, padx=5)
        self.start_num.set(1)
        
        ttk.Label(num_frame, text="编号位数:").pack(side=tk.LEFT, padx=(20, 5))
        self.num_digits = ttk.Spinbox(num_frame, from_=1, to=10, width=8)
        self.num_digits.pack(side=tk.LEFT, padx=5)
        self.num_digits.set(3)
        
        button_separator = ttk.Separator(main_frame, orient=tk.HORIZONTAL)
        button_separator.pack(fill=tk.X, pady=10)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        btn_preview = ttk.Button(button_frame, text="🔍 预览效果", 
                                  command=lambda: self.preview_rename(rename_window))
        btn_preview.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        btn_execute = ttk.Button(button_frame, text="✅ 执行重命名", 
                                  command=lambda: self.execute_rename(rename_window))
        btn_execute.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        btn_cancel = ttk.Button(button_frame, text="❌ 取消", 
                                 command=rename_window.destroy)
        btn_cancel.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill=tk.X, pady=10)
        
        tip_label = ttk.Label(bottom_frame, text="💡 提示：在主界面选中文件后点击'批量重命名'，可仅对选中文件操作", 
                               foreground="gray", font=("Arial", 9))
        tip_label.pack()
    
    def preview_rename(self, parent_window):
        if not hasattr(self, 'rename_target_files') or not self.rename_target_files:
            messagebox.showwarning("警告", "没有需要重命名的文件")
            return
        
        try:
            mode = self.rename_mode.get()
            prefix = self.prefix_entry.get()
            find_text = self.find_entry.get()
            replace_text = self.replace_entry.get()
            
            try:
                start_num = int(self.start_num.get())
            except:
                start_num = 1
            
            try:
                num_digits = int(self.num_digits.get())
            except:
                num_digits = 3
            
            preview_window = tk.Toplevel(parent_window)
            preview_window.title("重命名预览")
            preview_window.geometry("650x450")
            preview_window.minsize(600, 400)
            preview_window.transient(parent_window)
            
            ttk.Label(preview_window, text="重命名预览（原文件名 -> 新文件名）", 
                     font=("Arial", 11, "bold")).pack(pady=10)
            
            columns = ("序号", "原文件名", "新文件名")
            tree = ttk.Treeview(preview_window, columns=columns, show="headings")
            tree.heading("序号", text="序号")
            tree.heading("原文件名", text="原文件名")
            tree.heading("新文件名", text="新文件名")
            tree.column("序号", width=50, anchor=tk.CENTER)
            tree.column("原文件名", width=280)
            tree.column("新文件名", width=280)
            
            scrollbar_y = ttk.Scrollbar(preview_window, orient=tk.VERTICAL, command=tree.yview)
            scrollbar_x = ttk.Scrollbar(preview_window, orient=tk.HORIZONTAL, command=tree.xview)
            tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
            
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
            scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
            scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X, padx=10)
            
            for i, file_path in enumerate(self.rename_target_files):
                old_name = os.path.basename(file_path)
                name, ext = os.path.splitext(old_name)
                
                if mode == "prefix":
                    new_name = prefix + name + ext
                elif mode == "suffix":
                    new_name = name + prefix + ext
                elif mode == "replace":
                    if find_text:
                        new_name = name.replace(find_text, replace_text) + ext
                    else:
                        new_name = old_name
                elif mode == "sequence":
                    seq_num = str(start_num + i).zfill(num_digits)
                    new_name = prefix + seq_num + ext
                else:
                    new_name = old_name
                
                tree.insert("", tk.END, values=(i+1, old_name, new_name))
            
            btn_frame = ttk.Frame(preview_window)
            btn_frame.pack(fill=tk.X, padx=10, pady=10)
            
            ttk.Button(btn_frame, text="关闭", command=preview_window.destroy).pack(side=tk.RIGHT, padx=10)
            
            self.log(f"已生成重命名预览，共 {len(self.rename_target_files)} 个文件")
            
        except Exception as e:
            self.log(f"预览失败: {str(e)}")
            messagebox.showerror("错误", f"预览失败: {str(e)}")
    
    def execute_rename(self, window):
        if not hasattr(self, 'rename_target_files') or not self.rename_target_files:
            messagebox.showwarning("警告", "没有需要重命名的文件")
            return
        
        try:
            mode = self.rename_mode.get()
            prefix = self.prefix_entry.get()
            find_text = self.find_entry.get()
            replace_text = self.replace_entry.get()
            
            try:
                start_num = int(self.start_num.get())
            except:
                start_num = 1
            
            try:
                num_digits = int(self.num_digits.get())
            except:
                num_digits = 3
            
            if mode == "replace" and not find_text:
                messagebox.showwarning("警告", "替换文本模式需要输入'查找文本'")
                return
            
            if not messagebox.askyesno("确认重命名", 
                f"确定要重命名选中的 {len(self.rename_target_files)} 个文件吗？\n\n此操作不可撤销！"):
                return
            
            success_count = 0
            fail_count = 0
            renamed_mapping = {}
            
            temp_files = self.rename_target_files.copy()
            
            for i, file_path in enumerate(temp_files):
                try:
                    if not os.path.exists(file_path):
                        self.log(f"文件不存在: {file_path}")
                        fail_count += 1
                        continue
                    
                    dir_name = os.path.dirname(file_path)
                    old_name = os.path.basename(file_path)
                    name, ext = os.path.splitext(old_name)
                    
                    if mode == "prefix":
                        new_name = prefix + name + ext
                    elif mode == "suffix":
                        new_name = name + prefix + ext
                    elif mode == "replace":
                        new_name = name.replace(find_text, replace_text) + ext
                    elif mode == "sequence":
                        seq_num = str(start_num + i).zfill(num_digits)
                        new_name = prefix + seq_num + ext
                    else:
                        continue
                    
                    if old_name == new_name:
                        self.log(f"文件名未改变，跳过: {old_name}")
                        continue
                    
                    new_path = os.path.join(dir_name, new_name)
                    
                    if os.path.exists(new_path):
                        self.log(f"重命名失败: 目标文件已存在 {new_path}")
                        fail_count += 1
                        continue
                    
                    os.rename(file_path, new_path)
                    self.log(f"✅ 已重命名: {old_name} -> {new_name}")
                    
                    renamed_mapping[file_path] = new_path
                    success_count += 1
                    
                except Exception as e:
                    self.log(f"❌ 重命名失败: {file_path}, 错误: {str(e)}")
                    fail_count += 1
            
            for old_path, new_path in renamed_mapping.items():
                for item in self.file_tree.get_children():
                    values = self.file_tree.item(item, "values")
                    if values and len(values) >= 4 and values[3] == old_path:
                        if old_path in self.current_files:
                            self.current_files.remove(old_path)
                            self.current_files.append(new_path)
                        new_mod_time = datetime.fromtimestamp(os.path.getmtime(new_path)).strftime("%Y-%m-%d %H:%M:%S")
                        new_size = self.format_file_size(os.path.getsize(new_path))
                        self.file_tree.item(item, values=(
                            os.path.basename(new_path), 
                            values[1], 
                            new_size, 
                            new_path, 
                            new_mod_time
                        ))
                        break
            
            self.update_status(f"重命名完成: 成功 {success_count}, 失败 {fail_count}")
            self.log(f"重命名操作完成: 成功 {success_count}, 失败 {fail_count}")
            
            messagebox.showinfo("重命名完成", 
                f"✅ 成功重命名 {success_count} 个文件\n❌ 失败 {fail_count} 个文件")
            
            window.destroy()
            
        except Exception as e:
            self.log(f"执行重命名失败: {str(e)}")
            messagebox.showerror("错误", f"执行重命名失败: {str(e)}")
    
    def process_data(self):
        table_files = [f for f in self.current_files if f.lower().endswith(('.csv', '.xls', '.xlsx'))]
        
        if not table_files:
            messagebox.showwarning("警告", "请先添加CSV或Excel文件")
            return
        
        data_window = tk.Toplevel(self.root)
        data_window.title("数据处理")
        data_window.geometry("900x600")
        
        main_frame = ttk.Frame(data_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        left_frame = ttk.LabelFrame(main_frame, text="选择文件和处理选项", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        ttk.Label(left_frame, text="选择文件:").pack(anchor=tk.W)
        self.selected_data_file = tk.StringVar()
        file_combo = ttk.Combobox(left_frame, textvariable=self.selected_data_file, 
                                   values=[os.path.basename(f) for f in table_files], width=40)
        file_combo.pack(anchor=tk.W, pady=5)
        if table_files:
            file_combo.current(0)
        
        ttk.Label(left_frame, text="数据处理选项:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(15, 5))
        
        self.missing_values_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(left_frame, text="处理缺失值", variable=self.missing_values_var).pack(anchor=tk.W, pady=2)
        
        self.missing_method = tk.StringVar(value="drop")
        ttk.Radiobutton(left_frame, text="删除含缺失值的行", variable=self.missing_method, value="drop").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(left_frame, text="用均值填充（数值型）", variable=self.missing_method, value="mean").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(left_frame, text="用中位数填充（数值型）", variable=self.missing_method, value="median").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(left_frame, text="用众数填充", variable=self.missing_method, value="mode").pack(anchor=tk.W, padx=20)
        
        self.duplicates_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(left_frame, text="删除重复值", variable=self.duplicates_var).pack(anchor=tk.W, pady=(10, 2))
        
        self.format_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(left_frame, text="格式转换", variable=self.format_var).pack(anchor=tk.W, pady=(10, 2))
        
        self.format_column = tk.StringVar()
        ttk.Label(left_frame, text="目标列名:").pack(anchor=tk.W, pady=2)
        ttk.Entry(left_frame, textvariable=self.format_column, width=30).pack(anchor=tk.W)
        
        self.format_type = tk.StringVar(value="datetime")
        ttk.Radiobutton(left_frame, text="转换为日期时间", variable=self.format_type, value="datetime").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(left_frame, text="转换为数值", variable=self.format_type, value="numeric").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(left_frame, text="转换为字符串", variable=self.format_type, value="string").pack(anchor=tk.W, padx=20)
        
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(button_frame, text="预览数据", command=self.preview_data).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="执行处理并保存", command=self.execute_data_processing).pack(fill=tk.X, pady=2)
        
        right_frame = ttk.LabelFrame(main_frame, text="数据预览", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        columns = []
        self.data_tree = ttk.Treeview(right_frame, columns=columns, show="headings")
        
        scrollbar_y = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.data_tree.yview)
        scrollbar_x = ttk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.data_tree.xview)
        self.data_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.data_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
    
    def load_data_file(self, file_path):
        try:
            if file_path.lower().endswith('.csv'):
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                df = pd.read_excel(file_path)
            return df
        except Exception as e:
            self.log(f"加载数据文件失败: {file_path}, 错误: {str(e)}")
            messagebox.showerror("错误", f"加载文件失败: {str(e)}")
            return None
    
    def preview_data(self):
        file_name = self.selected_data_file.get()
        if not file_name:
            messagebox.showwarning("警告", "请先选择文件")
            return
        
        file_path = None
        for f in self.current_files:
            if os.path.basename(f) == file_name:
                file_path = f
                break
        
        if not file_path:
            return
        
        df = self.load_data_file(file_path)
        if df is None:
            return
        
        for col in self.data_tree["columns"]:
            self.data_tree.heading(col, text="")
            self.data_tree.column(col, width=0)
        
        columns = list(df.columns)
        self.data_tree["columns"] = columns
        
        for col in columns:
            self.data_tree.heading(col, text=col)
            self.data_tree.column(col, width=100)
        
        for item in self.data_tree.get_children():
            self.data_tree.delete(item)
        
        for i, row in df.head(50).iterrows():
            self.data_tree.insert("", tk.END, values=list(row))
        
        self.log(f"已加载数据预览: {file_name}, {len(df)} 行, {len(df.columns)} 列")
        self.log(f"数据信息:\n{df.info()}")
        self.log(f"描述统计:\n{df.describe().to_string()}")
    
    def execute_data_processing(self):
        file_name = self.selected_data_file.get()
        if not file_name:
            messagebox.showwarning("警告", "请先选择文件")
            return
        
        file_path = None
        for f in self.current_files:
            if os.path.basename(f) == file_name:
                file_path = f
                break
        
        if not file_path:
            return
        
        df = self.load_data_file(file_path)
        if df is None:
            return
        
        original_rows = len(df)
        original_cols = len(df.columns)
        
        if self.missing_values_var.get():
            method = self.missing_method.get()
            missing_count = df.isnull().sum().sum()
            
            if method == "drop":
                df = df.dropna()
                self.log(f"删除含缺失值的行: 原 {original_rows} 行, 现 {len(df)} 行, 删除了 {original_rows - len(df)} 行")
            elif method == "mean":
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                for col in numeric_cols:
                    if df[col].isnull().any():
                        df[col].fillna(df[col].mean(), inplace=True)
                self.log(f"用均值填充缺失值: 共填充 {missing_count} 个缺失值")
            elif method == "median":
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                for col in numeric_cols:
                    if df[col].isnull().any():
                        df[col].fillna(df[col].median(), inplace=True)
                self.log(f"用中位数填充缺失值: 共填充 {missing_count} 个缺失值")
            elif method == "mode":
                for col in df.columns:
                    if df[col].isnull().any():
                        mode_val = df[col].mode()[0] if not df[col].mode().empty else ""
                        df[col].fillna(mode_val, inplace=True)
                self.log(f"用众数填充缺失值: 共填充 {missing_count} 个缺失值")
        
        if self.duplicates_var.get():
            duplicate_count = df.duplicated().sum()
            if duplicate_count > 0:
                df = df.drop_duplicates()
                self.log(f"删除重复值: 原 {original_rows} 行, 现 {len(df)} 行, 删除了 {duplicate_count} 行")
        
        if self.format_var.get():
            col_name = self.format_column.get()
            format_type = self.format_type.get()
            
            if col_name and col_name in df.columns:
                try:
                    if format_type == "datetime":
                        df[col_name] = pd.to_datetime(df[col_name], errors='coerce')
                        self.log(f"转换列 {col_name} 为日期时间格式")
                    elif format_type == "numeric":
                        df[col_name] = pd.to_numeric(df[col_name], errors='coerce')
                        self.log(f"转换列 {col_name} 为数值格式")
                    elif format_type == "string":
                        df[col_name] = df[col_name].astype(str)
                        self.log(f"转换列 {col_name} 为字符串格式")
                except Exception as e:
                    self.log(f"格式转换失败: {str(e)}")
        
        dir_name = os.path.dirname(file_path)
        name, ext = os.path.splitext(file_name)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_name = f"{name}_processed_{timestamp}{ext}"
        new_path = os.path.join(dir_name, new_name)
        
        try:
            if ext.lower() == '.csv':
                df.to_csv(new_path, index=False, encoding='utf-8-sig')
            else:
                df.to_excel(new_path, index=False)
            
            self.log(f"已保存处理后的数据到: {new_path}")
            self.add_file_to_list(new_path)
            messagebox.showinfo("处理完成", f"数据处理完成！\n保存为: {new_name}\n\n处理统计:\n- 原数据: {original_rows} 行, {original_cols} 列\n- 处理后: {len(df)} 行, {len(df.columns)} 列")
        except Exception as e:
            self.log(f"保存文件失败: {str(e)}")
            messagebox.showerror("错误", f"保存文件失败: {str(e)}")
    
    def visualize_data(self):
        table_files = [f for f in self.current_files if f.lower().endswith(('.csv', '.xls', '.xlsx'))]
        
        if not table_files:
            messagebox.showwarning("警告", "请先添加CSV或Excel文件")
            return
        
        viz_window = tk.Toplevel(self.root)
        viz_window.title("数据可视化")
        viz_window.geometry("1000x700")
        
        main_frame = ttk.Frame(viz_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        control_frame = ttk.LabelFrame(main_frame, text="可视化设置", padding=10)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        ttk.Label(control_frame, text="选择文件:").pack(anchor=tk.W)
        self.viz_file = tk.StringVar()
        file_combo = ttk.Combobox(control_frame, textvariable=self.viz_file, 
                                   values=[os.path.basename(f) for f in table_files], width=30)
        file_combo.pack(anchor=tk.W, pady=5)
        if table_files:
            file_combo.current(0)
        
        ttk.Label(control_frame, text="图表类型:").pack(anchor=tk.W, pady=(15, 5))
        self.chart_type = tk.StringVar(value="line")
        
        chart_types = [
            ("折线图", "line"),
            ("柱状图", "bar"),
            ("直方图", "hist"),
            ("散点图", "scatter"),
            ("箱线图", "box"),
            ("饼图", "pie"),
        ]
        
        for text, value in chart_types:
            ttk.Radiobutton(control_frame, text=text, variable=self.chart_type, value=value).pack(anchor=tk.W)
        
        ttk.Label(control_frame, text="X轴列:").pack(anchor=tk.W, pady=(15, 5))
        self.x_column = tk.StringVar()
        self.x_combo = ttk.Combobox(control_frame, textvariable=self.x_column, width=30)
        self.x_combo.pack(anchor=tk.W)
        
        ttk.Label(control_frame, text="Y轴列:").pack(anchor=tk.W, pady=(10, 5))
        self.y_column = tk.StringVar()
        self.y_combo = ttk.Combobox(control_frame, textvariable=self.y_column, width=30)
        self.y_combo.pack(anchor=tk.W)
        
        ttk.Label(control_frame, text="图表标题:").pack(anchor=tk.W, pady=(15, 5))
        self.chart_title = tk.StringVar(value="数据可视化")
        ttk.Entry(control_frame, textvariable=self.chart_title, width=30).pack(anchor=tk.W)
        
        ttk.Button(control_frame, text="加载列名", command=self.load_columns).pack(anchor=tk.W, pady=10)
        ttk.Button(control_frame, text="生成图表", command=self.generate_chart).pack(anchor=tk.W, pady=5)
        ttk.Button(control_frame, text="保存图表", command=self.save_chart).pack(anchor=tk.W, pady=5)
        
        chart_frame = ttk.LabelFrame(main_frame, text="图表显示", padding=10)
        chart_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.current_df = None
        self.current_chart = None
    
    def load_columns(self):
        file_name = self.viz_file.get()
        if not file_name:
            messagebox.showwarning("警告", "请先选择文件")
            return
        
        file_path = None
        for f in self.current_files:
            if os.path.basename(f) == file_name:
                file_path = f
                break
        
        if not file_path:
            return
        
        self.current_df = self.load_data_file(file_path)
        if self.current_df is None:
            return
        
        columns = list(self.current_df.columns)
        self.x_combo['values'] = columns
        self.y_combo['values'] = columns
        
        if columns:
            self.x_combo.current(0)
            if len(columns) > 1:
                self.y_combo.current(1)
        
        self.log(f"已加载列名: {columns}")
    
    def generate_chart(self):
        if self.current_df is None:
            messagebox.showwarning("警告", "请先加载数据文件")
            return
        
        x_col = self.x_column.get()
        y_col = self.y_column.get()
        chart_type = self.chart_type.get()
        title = self.chart_title.get()
        
        if not x_col or not y_col:
            messagebox.showwarning("警告", "请选择X轴和Y轴列")
            return
        
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        
        try:
            if chart_type == "line":
                ax.plot(self.current_df[x_col], self.current_df[y_col], marker='o')
                ax.set_xlabel(x_col)
                ax.set_ylabel(y_col)
            elif chart_type == "bar":
                ax.bar(self.current_df[x_col].astype(str), self.current_df[y_col])
                ax.set_xlabel(x_col)
                ax.set_ylabel(y_col)
                plt.xticks(rotation=45)
            elif chart_type == "hist":
                ax.hist(self.current_df[y_col].dropna(), bins=20, edgecolor='black')
                ax.set_xlabel(y_col)
                ax.set_ylabel("频数")
            elif chart_type == "scatter":
                ax.scatter(self.current_df[x_col], self.current_df[y_col])
                ax.set_xlabel(x_col)
                ax.set_ylabel(y_col)
            elif chart_type == "box":
                ax.boxplot(self.current_df[y_col].dropna())
                ax.set_ylabel(y_col)
            elif chart_type == "pie":
                data = self.current_df.groupby(x_col)[y_col].sum()
                ax.pie(data, labels=data.index, autopct='%1.1f%%', startangle=90)
                ax.axis('equal')
            
            ax.set_title(title)
            self.fig.tight_layout()
            self.canvas.draw()
            
            self.log(f"已生成 {chart_type} 图表")
        except Exception as e:
            self.log(f"生成图表失败: {str(e)}")
            messagebox.showerror("错误", f"生成图表失败: {str(e)}")
    
    def save_chart(self):
        if not hasattr(self, 'fig') or self.fig is None:
            messagebox.showwarning("警告", "请先生成图表")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存图表",
            defaultextension=".png",
            filetypes=[
                ("PNG图片", "*.png"),
                ("JPEG图片", "*.jpg;*.jpeg"),
                ("PDF文件", "*.pdf"),
                ("SVG文件", "*.svg"),
            ]
        )
        
        if file_path:
            try:
                self.fig.savefig(file_path, dpi=300, bbox_inches='tight')
                self.log(f"图表已保存到: {file_path}")
                self.add_file_to_list(file_path)
                messagebox.showinfo("保存成功", f"图表已保存到:\n{file_path}")
            except Exception as e:
                self.log(f"保存图表失败: {str(e)}")
                messagebox.showerror("错误", f"保存图表失败: {str(e)}")
    
    def show_about(self):
        messagebox.showinfo("关于", "文件处理工具 v1.0\n\n功能:\n- 批量重命名文件\n- 数据处理（缺失值、重复值、格式转换）\n- 数据可视化\n- 操作日志记录")


def main():
    root = tk.Tk()
    app = FileProcessorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
