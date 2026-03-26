import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from PIL import Image, ImageTk
import json
import shutil
import uuid
from pathlib import Path
from datetime import datetime
import os


class NailCollectionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("💅 美甲收藏夹")
        self.root.geometry("500x400")
        self.root.configure(bg='#FFF0F5')

        # 初始化存储路径
        self.base_path = Path("nail_collection")
        self.img_path = self.base_path / "images"
        self.thumb_path = self.base_path / "thumbnails"
        self.json_path = self.base_path / "data.json"

        # 确保目录存在
        self.img_path.mkdir(parents=True, exist_ok=True)
        self.thumb_path.mkdir(parents=True, exist_ok=True)

        # 加载数据（修复：更健壮的数据初始化）
        self.data = self.load_data()

        # 关键修复：强制检查并初始化标签（无论文件是否存在）
        if not self.data.get("tags") or len(self.data.get("tags", {})) == 0:
            print("初始化默认标签...")
            self.init_default_tags()
            self.save_data()
            print(f"已创建 {len(self.data['tags'])} 个标签")

        # 显示主界面
        self.show_start_screen()

    def load_data(self):
        """加载数据，如果文件损坏返回空结构"""
        if self.json_path.exists():
            try:
                with open(self.json_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if not content:
                        return {"images": {}, "tags": {}}
                    loaded = json.loads(content)
                    # 确保结构完整
                    if not isinstance(loaded.get("tags"), dict):
                        loaded["tags"] = {}
                    if not isinstance(loaded.get("images"), dict):
                        loaded["images"] = {}
                    return loaded
            except Exception as e:
                print(f"读取数据失败: {e}")
                return {"images": {}, "tags": {}}
        return {"images": {}, "tags": {}}

    def save_data(self):
        """保存数据"""
        try:
            with open(self.json_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {e}")

    def init_default_tags(self):
        """初始化完整的五级分类标签体系"""
        default_tags = {
            # 工艺/材质
            "光疗": "工艺/材质", "甲油胶": "工艺/材质", "水晶甲": "工艺/材质",
            "贴片美甲": "工艺/材质", "延长甲": "工艺/材质", "晕染": "工艺/材质",
            "渐变": "工艺/材质", "猫眼": "工艺/材质", "魔镜粉": "工艺/材质",
            "磨砂": "工艺/材质", "亮面": "工艺/材质", "浮雕": "工艺/材质",
            # 图案/元素
            "法式": "图案/元素", "手绘": "图案/元素", "贴钻": "图案/元素",
            "花卉": "图案/元素", "卡通": "图案/元素", "几何": "图案/元素",
            "豹纹": "图案/元素", "棋盘格": "图案/元素", "大理石纹": "图案/元素",
            # 颜色系
            "裸色": "颜色系", "粉色系": "颜色系", "红色系": "颜色系",
            "黑色系": "颜色系", "白色系": "颜色系", "马卡龙": "颜色系",
            "莫兰迪": "颜色系", "金属色": "颜色系",
            # 场合/风格
            "日常": "场合/风格", "婚甲": "场合/风格", "职场": "场合/风格",
            "派对": "场合/风格", "极简": "场合/风格", "奢华": "场合/风格",
            "可爱": "场合/风格", "Ins风": "场合/风格", "Y2K": "场合/风格",
            # 甲型
            "短圆甲": "甲型", "短方甲": "甲型", "方圆甲": "甲型",
            "椭圆甲": "甲型", "梯形甲": "甲型", "尖形甲": "甲型",
            "杏仁甲": "甲型", "芭蕾甲": "甲型"
        }

        self.data["tags"] = {}
        for tag, cat in default_tags.items():
            self.data["tags"][tag] = {"category": cat, "count": 0}

    def show_start_screen(self):
        """开始界面"""
        for widget in self.root.winfo_children():
            widget.destroy()

        container = tk.Frame(self.root, bg='#FFF0F5')
        container.pack(expand=True, fill=tk.BOTH, padx=50, pady=30)

        tk.Label(container, text="美甲灵感收藏夹", font=('Arial', 24, 'bold'),
                 bg='#FFF0F5', fg='#FF1493').pack(pady=20)

        # 显示状态
        tag_count = len(self.data.get("tags", {}))
        cat_count = len(set(t.get("category") for t in self.data.get("tags", {}).values()))
        tk.Label(container, text=f"系统就绪 | {tag_count}个标签 | {cat_count}个分类",
                 bg='#FFF0F5', fg='#666', font=('Arial', 9)).pack()

        btn_frame = tk.Frame(container, bg='#FFF0F5')
        btn_frame.pack(expand=True, pady=20)

        tk.Button(btn_frame, text="📤 上传图片", font=('Arial', 18, 'bold'),
                  bg='#FF69B4', fg='white', width=15, height=3,
                  relief=tk.FLAT, cursor='hand2',
                  command=self.show_upload_dialog).pack(pady=10)

        tk.Button(btn_frame, text="🔍 搜索图片", font=('Arial', 18, 'bold'),
                  bg='#FFB6C1', fg='white', width=15, height=3,
                  relief=tk.FLAT, cursor='hand2',
                  command=self.show_search_dialog).pack(pady=10)

        # 底部工具栏
        bottom = tk.Frame(container, bg='#FFF0F5')
        bottom.pack(side=tk.BOTTOM, fill=tk.X, pady=10)

        img_count = len(self.data.get("images", {}))
        tk.Label(bottom, text=f"已收藏 {img_count} 张图片",
                 bg='#FFF0F5', fg='#666', font=('Arial', 9)).pack(side=tk.LEFT)

        tk.Button(bottom, text="重置标签", fg='#999', relief=tk.FLAT,
                  command=self.reset_tags).pack(side=tk.RIGHT)

    def reset_tags(self):
        """重置标签"""
        if messagebox.askyesno("确认", "重置为默认标签？自定义标签将丢失"):
            self.init_default_tags()
            self.save_data()
            messagebox.showinfo("完成", f"已重置 {len(self.data['tags'])} 个标签")
            self.show_start_screen()

    def get_tags_by_category(self):
        """按分类整理标签"""
        categories = {}
        for tag, info in self.data.get("tags", {}).items():
            cat = info.get("category", "其他")
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(tag)
        return {k: sorted(v) for k, v in sorted(categories.items())}

    def show_upload_dialog(self):
        """上传流程 - 修复：移除了错误的空标签检查"""
        files = filedialog.askopenfilenames(
            title="选择美甲图片",
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.webp *.gif *.bmp")]
        )
        if not files:
            return

        # 关键修复：不再在这里检查标签是否为空，因为初始化时已确保有数据
        # 如果还是为空，显示错误但提供重置按钮
        categories = self.get_tags_by_category()
        if not categories:
            if messagebox.askyesno("错误", "标签库为空，是否立即重置？"):
                self.reset_tags()
                # 重置后重新获取
                categories = self.get_tags_by_category()
            if not categories:
                return

        # 创建标签选择窗口
        tag_dialog = tk.Toplevel(self.root)
        tag_dialog.title("选择标签分类")
        tag_dialog.geometry("900x700")
        tag_dialog.transient(self.root)
        tag_dialog.grab_set()

        tk.Label(tag_dialog, text=f"已选择 {len(files)} 张图片，请在下方勾选标签：",
                 font=('Arial', 12, 'bold'), fg='#FF1493').pack(pady=10)

        # 创建 Notebook
        notebook = ttk.Notebook(tag_dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        tag_vars = {}

        # 分类颜色
        color_map = {
            "工艺/材质": "#FFE4E1", "图案/元素": "#E6E6FA",
            "颜色系": "#F0FFF0", "场合/风格": "#FFFACD", "甲型": "#E0FFFF"
        }

        # 关键修复：确保所有分类都创建页面，即使为空
        for cat_name in sorted(categories.keys()):
            frame = tk.Frame(notebook, bg=color_map.get(cat_name, "#FFF0F5"))
            notebook.add(frame, text=f"  {cat_name}  ")

            tags = categories[cat_name]

            # 网格布局
            row, col = 0, 0
            for tag in tags:
                var = tk.BooleanVar()
                cb = tk.Checkbutton(frame, text=tag, variable=var,
                                    font=('Arial', 10),
                                    bg=color_map.get(cat_name, "#FFF0F5"),
                                    selectcolor='#FF69B4', anchor=tk.W)
                cb.grid(row=row, column=col, sticky=tk.W, padx=10, pady=5)
                tag_vars[tag] = var
                col += 1
                if col > 2:
                    col = 0
                    row += 1

            # 如果该分类没有标签，显示提示
            if not tags:
                tk.Label(frame, text="该分类暂无标签",
                         bg=color_map.get(cat_name, "#FFF0F5")).pack(pady=50)

        # 添加新标签区域
        add_frame = tk.LabelFrame(tag_dialog, text="添加自定义标签", font=('Arial', 10))
        add_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(add_frame, text="新标签名:").pack(side=tk.LEFT, padx=5)
        new_tag_entry = tk.Entry(add_frame, width=15)
        new_tag_entry.pack(side=tk.LEFT, padx=5)

        tk.Label(add_frame, text="分类:").pack(side=tk.LEFT, padx=5)
        cat_combo = ttk.Combobox(add_frame, values=list(categories.keys()),
                                 width=15, state='readonly')
        if categories:
            cat_combo.set(list(categories.keys())[0])
        cat_combo.pack(side=tk.LEFT, padx=5)

        def add_new_tag():
            new_tag = new_tag_entry.get().strip()
            if not new_tag:
                return

            selected_cat = cat_combo.get()
            if not selected_cat:
                return

            if new_tag in self.data["tags"]:
                messagebox.showwarning("提示", f"标签 [{new_tag}] 已存在！")
                return

            self.data["tags"][new_tag] = {"category": selected_cat, "count": 0}
            self.save_data()
            messagebox.showinfo("成功", f"已添加 [{new_tag}] 到 [{selected_cat}]")
            tag_dialog.destroy()
            self.show_upload_dialog()

        tk.Button(add_frame, text="➕ 添加", bg='#FFB6C1', command=add_new_tag).pack(side=tk.LEFT, padx=10)

        # 底部按钮
        btn_frame = tk.Frame(tag_dialog)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        def confirm_upload():
            selected_tags = [tag for tag, var in tag_vars.items() if var.get()]

            if not selected_tags:
                messagebox.showwarning("提示", "请至少选择一个标签")
                return

            # 处理图片
            success = 0
            for file_path in files:
                try:
                    src = Path(file_path)
                    ext = src.suffix.lower()
                    new_name = f"{datetime.now().strftime('%Y%m%d')}_{uuid.uuid4().hex[:8]}{ext}"
                    dst = self.img_path / new_name

                    shutil.copy(src, dst)

                    # 生成缩略图
                    thumb_path = self.thumb_path / f"{new_name}.jpg"
                    with Image.open(dst) as img:
                        img.thumbnail((300, 300), Image.Resampling.LANCZOS)
                        if img.mode in ('RGBA', 'P'):
                            img = img.convert('RGB')
                        img.save(thumb_path, "JPEG", quality=85)

                    # 保存索引
                    if "images" not in self.data:
                        self.data["images"] = {}

                    self.data["images"][new_name] = {
                        "original": str(dst),
                        "thumb": str(thumb_path),
                        "tags": selected_tags.copy(),
                        "added": datetime.now().isoformat()
                    }

                    # 更新计数
                    for tag in selected_tags:
                        if tag in self.data["tags"]:
                            self.data["tags"][tag]["count"] = self.data["tags"][tag].get("count", 0) + 1

                    success += 1
                except Exception as e:
                    print(f"处理失败: {e}")

            self.save_data()
            tag_dialog.destroy()
            messagebox.showinfo("完成", f"成功上传 {success} 张图片！\n标签: {', '.join(selected_tags)}")
            self.show_start_screen()

        tk.Button(btn_frame, text="确认上传", bg='#FF69B4', fg='white',
                  font=('Arial', 12, 'bold'), width=15, command=confirm_upload).pack(side=tk.RIGHT, padx=5)
        tk.Button(btn_frame, text="取消", width=10,
                  command=tag_dialog.destroy).pack(side=tk.RIGHT)

    def show_search_dialog(self):
        """搜索流程 - 修复：垂直滚动，整齐排列"""
        search_win = tk.Toplevel(self.root)
        search_win.title("搜索美甲图片")
        search_win.geometry("900x700")
        search_win.transient(self.root)

        # 上方筛选区域 - 垂直滚动
        filter_frame = tk.LabelFrame(search_win, text="标签筛选（可多选）",
                                     font=('Arial', 12, 'bold'))
        filter_frame.pack(fill=tk.X, padx=10, pady=10, ipady=5)

        # Canvas + 垂直滚动条
        canvas = tk.Canvas(filter_frame, height=350, bg='#FFF0F5')
        scrollbar = ttk.Scrollbar(filter_frame, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg='#FFF0F5')

        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        canvas_window = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

        # 鼠标滚轮支持
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        categories = self.get_tags_by_category()
        tag_vars = {}

        color_map = {
            "工艺/材质": "#FFE4E1", "图案/元素": "#E6E6FA",
            "颜色系": "#F0FFF0", "场合/风格": "#FFFACD", "甲型": "#E0FFFF"
        }

        # 关键修复：垂直排列，每行1个分类框（避免拥挤和重复）
        for idx, cat_name in enumerate(sorted(categories.keys())):
            # 分类框容器 - 使用Frame确保独立布局
            cat_container = tk.Frame(scroll_frame, bg='#FFF0F5', padx=10, pady=5)
            cat_container.pack(fill=tk.X, pady=5)

            # 分类标题栏（带颜色）
            title_frame = tk.Frame(cat_container, bg=color_map.get(cat_name, "#FFB6C1"),
                                   relief=tk.RIDGE, bd=1)
            title_frame.pack(fill=tk.X)

            tk.Label(title_frame, text=f"  {cat_name}  ",
                     bg=color_map.get(cat_name, "#FFB6C1"),
                     font=('Arial', 10, 'bold'), anchor=tk.W).pack(side=tk.LEFT, padx=5, pady=3)

            # 标签容器 - 使用Frame+pack垂直排列，确保不重叠
            tags_frame = tk.Frame(cat_container, bg='white', relief=tk.SUNKEN, bd=1)
            tags_frame.pack(fill=tk.X, expand=True)

            tags = categories[cat_name]

            # 使用两列布局，但确保整齐
            left_col = tk.Frame(tags_frame, bg='white')
            left_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
            right_col = tk.Frame(tags_frame, bg='white')
            right_col.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

            # 均分标签到两列
            mid = (len(tags) + 1) // 2
            left_tags = tags[:mid]
            right_tags = tags[mid:]

            # 左列
            for tag in left_tags:
                var = tk.BooleanVar()
                cb = tk.Checkbutton(left_col, text=tag, variable=var,
                                    bg='white', font=('Arial', 9),
                                    anchor=tk.W, padx=5, pady=2)
                cb.pack(fill=tk.X, anchor=tk.W)
                tag_vars[tag] = var

            # 右列
            for tag in right_tags:
                var = tk.BooleanVar()
                cb = tk.Checkbutton(right_col, text=tag, variable=var,
                                    bg='white', font=('Arial', 9),
                                    anchor=tk.W, padx=5, pady=2)
                cb.pack(fill=tk.X, anchor=tk.W)
                tag_vars[tag] = var

            # 如果该分类没有标签
            if not tags:
                tk.Label(tags_frame, text="暂无标签", bg='white', fg='gray').pack(pady=20)

        # 更新滚动区域
        def update_scrollregion(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            # 确保窗口宽度适应Canvas
            canvas.itemconfig(canvas_window, width=canvas.winfo_width())

        scroll_frame.bind("<Configure>", update_scrollregion)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))

        # 按钮区域
        btn_frame = tk.Frame(search_win)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        match_mode = tk.BooleanVar(value=False)
        tk.Checkbutton(btn_frame, text="匹配所有选中标签（AND）",
                       variable=match_mode).pack(side=tk.LEFT)

        result_label = tk.Label(btn_frame, text="", font=('Arial', 10, 'bold'), fg='#FF1493')
        result_label.pack(side=tk.RIGHT, padx=10)

        # 结果区域
        result_frame = tk.LabelFrame(search_win, text="搜索结果", font=('Arial', 11))
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 结果网格（垂直滚动）
        canvas_y = tk.Canvas(result_frame, bg='#FFF0F5')
        v_scroll = ttk.Scrollbar(result_frame, orient="vertical", command=canvas_y.yview)
        grid_frame = tk.Frame(canvas_y, bg='#FFF0F5')

        canvas_y.configure(yscrollcommand=v_scroll.set)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        canvas_y.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        canvas_window_y = canvas_y.create_window((0, 0), window=grid_frame, anchor="nw")

        def on_configure(event=None):
            canvas_y.configure(scrollregion=canvas_y.bbox("all"))
            canvas_y.itemconfig(canvas_window_y, width=canvas_y.winfo_width())

        grid_frame.bind("<Configure>", on_configure)
        canvas_y.bind("<Configure>", lambda e: canvas_y.itemconfig(canvas_window_y, width=e.width))

        def do_search():
            for widget in grid_frame.winfo_children():
                widget.destroy()

            selected = {tag for tag, var in tag_vars.items() if var.get()}

            if not selected:
                result_label.config(text="请选择标签")
                return

            # 筛选逻辑...
            results = []
            for filename, info in self.data.get("images", {}).items():
                img_tags = set(info.get("tags", []))
                if match_mode.get():
                    if selected <= img_tags:
                        results.append((filename, info))
                else:
                    if selected & img_tags:
                        results.append((filename, info))

            result_label.config(text=f"找到 {len(results)} 张")

            if not results:
                tk.Label(grid_frame, text="无匹配图片", bg='#FFF0F5', font=('Arial', 14)).pack(pady=50)
                return

            # 显示网格（每行4个）
            row, col = 0, 0
            for filename, info in sorted(results, key=lambda x: x[1].get('added', ''), reverse=True):
                self.create_result_card(grid_frame, filename, info, row, col)
                col += 1
                if col > 3:
                    col = 0
                    row += 1

            for i in range(4):
                grid_frame.columnconfigure(i, weight=1)

        tk.Button(btn_frame, text="🔍 搜索", bg='#FF69B4', fg='white',
                  font=('Arial', 11, 'bold'), command=do_search).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🏠 返回", command=search_win.destroy).pack(side=tk.LEFT, padx=5)

        def on_configure(event):
            canvas_y.configure(scrollregion=canvas_y.bbox("all"))
            canvas_y.itemconfig(canvas_window, width=event.width)

        grid_frame.bind("<Configure>", on_configure)
        canvas_y.bind("<Configure>", lambda e: canvas_y.itemconfig(canvas_window, width=e.width))

        def do_search():
            for widget in grid_frame.winfo_children():
                widget.destroy()

            selected = {tag for tag, var in tag_vars.items() if var.get()}

            if not selected:
                result_label.config(text="请选择标签")
                return

            # 筛选
            results = []
            for filename, info in self.data.get("images", {}).items():
                img_tags = set(info.get("tags", []))
                if match_mode.get():
                    if selected <= img_tags:
                        results.append((filename, info))
                else:
                    if selected & img_tags:
                        results.append((filename, info))

            result_label.config(text=f"找到 {len(results)} 张")

            if not results:
                tk.Label(grid_frame, text="无匹配图片", bg='#FFF0F5', font=('Arial', 14)).pack(pady=50)
                return

            # 显示网格
            row, col = 0, 0
            for filename, info in sorted(results, key=lambda x: x[1].get('added', ''), reverse=True):
                self.create_result_card(grid_frame, filename, info, row, col)
                col += 1
                if col > 3:
                    col = 0
                    row += 1

            for i in range(4):
                grid_frame.columnconfigure(i, weight=1)

        tk.Button(btn_frame, text="🔍 搜索", bg='#FF69B4', fg='white',
                  font=('Arial', 11, 'bold'), command=do_search).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🏠 返回", command=search_win.destroy).pack(side=tk.LEFT, padx=5)

    def create_result_card(self, parent, filename, info, row, col):
        """创建结果卡片"""
        card = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=2)
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        try:
            with Image.open(info['thumb']) as img:
                img.thumbnail((180, 180))
                photo = ImageTk.PhotoImage(img)

                lbl = tk.Label(card, image=photo, bg='white', cursor='hand2')
                lbl.image = photo
                lbl.pack(padx=5, pady=5)
                lbl.bind("<Button-1>", lambda e: self.view_image(filename))
        except:
            tk.Label(card, text="[加载失败]", bg='white').pack(padx=5, pady=20)

        # 标签显示（带颜色）
        tags = info.get("tags", [])[:3]
        tag_frame = tk.Frame(card, bg='white')
        tag_frame.pack(fill=tk.X, padx=5, pady=5)

        color_map = {
            "工艺/材质": "#FFE4E1", "图案/元素": "#E6E6FA",
            "颜色系": "#F0FFF0", "场合/风格": "#FFFACD", "甲型": "#E0FFFF"
        }

        for tag in tags:
            cat = self.data["tags"].get(tag, {}).get("category", "")
            bg_color = color_map.get(cat, "#FFB6C1")
            tk.Label(tag_frame, text=tag, bg=bg_color, font=('Arial', 8), padx=3).pack(side=tk.LEFT, padx=2)

    def view_image(self, filename):
        """查看大图"""
        info = self.data["images"][filename]

        win = tk.Toplevel(self.root)
        win.title(filename)
        win.geometry("800x700")

        try:
            with Image.open(info['original']) as img:
                img.thumbnail((750, 550), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                tk.Label(win, image=photo).image = photo
                tk.Label(win, image=photo).pack(pady=10)
        except Exception as e:
            tk.Label(win, text=f"无法加载: {e}").pack()

        # 标签详情（按分类分组）
        info_frame = tk.Frame(win)
        info_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(info_frame, text="标签详情:", font=('Arial', 11, 'bold')).pack(anchor=tk.W)

        tags_by_cat = {}
        for tag in info.get("tags", []):
            cat = self.data["tags"].get(tag, {}).get("category", "其他")
            tags_by_cat.setdefault(cat, []).append(tag)

        for cat, tags in tags_by_cat.items():
            line = tk.Frame(info_frame)
            line.pack(fill=tk.X, pady=2)
            tk.Label(line, text=f"[{cat}]", font=('Arial', 9, 'bold'),
                     fg='#FF1493', width=10, anchor=tk.W).pack(side=tk.LEFT)
            tk.Label(line, text="、".join(tags), font=('Arial', 9)).pack(side=tk.LEFT)

        def edit_tags():
            current = "、".join(info.get("tags", []))
            new = simpledialog.askstring("编辑", "修改标签（用逗号分隔）:", initialvalue=current)
            if new is not None:
                info["tags"] = [t.strip() for t in new.replace("、", ",").split(",") if t.strip()]
                self.save_data()
                messagebox.showinfo("完成", "标签已更新")
                win.destroy()

        tk.Button(win, text="✏️ 编辑标签", command=edit_tags, bg='#FFB6C1').pack(pady=10)


if __name__ == "__main__":
    root = tk.Tk()
    app = NailCollectionApp(root)
    root.mainloop()