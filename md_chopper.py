#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MD文件内容提取器
从Markdown文件中提取指定行范围的内容并保存为新文件
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import re
from pathlib import Path


class MDChopper:
    def __init__(self, root):
        self.root = root
        self.root.title("MD文件内容提取器")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # 变量
        self.file_path = tk.StringVar()
        self.start_line = tk.StringVar(value="1")
        self.end_line = tk.StringVar(value="1")
        self.status_text = tk.StringVar(value="请选择MD文件")
        
        # 文件内容缓存
        self.file_lines = []
        
        self.setup_ui()
    
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # 文件选择区域
        file_frame = ttk.LabelFrame(main_frame, text="文件选择", padding="5")
        file_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Button(file_frame, text="浏览", command=self.browse_file).grid(row=0, column=0, padx=(0, 10))
        ttk.Entry(file_frame, textvariable=self.file_path, state="readonly").grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # 行号输入区域
        line_frame = ttk.LabelFrame(main_frame, text="行号设置", padding="5")
        line_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(line_frame, text="起始行:").grid(row=0, column=0, padx=(0, 5))
        start_entry = ttk.Entry(line_frame, textvariable=self.start_line, width=10)
        start_entry.grid(row=0, column=1, padx=(0, 20))
        start_entry.bind('<KeyRelease>', self.on_line_change)
        
        ttk.Label(line_frame, text="结束行:").grid(row=0, column=2, padx=(0, 5))
        end_entry = ttk.Entry(line_frame, textvariable=self.end_line, width=10)
        end_entry.grid(row=0, column=3, padx=(0, 20))
        end_entry.bind('<KeyRelease>', self.on_line_change)
        
        ttk.Button(line_frame, text="预览提取", command=self.preview_content).grid(row=0, column=4, padx=(10, 0))
        
        # 内容预览区域
        preview_frame = ttk.LabelFrame(main_frame, text="内容预览", padding="5")
        preview_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.rowconfigure(0, weight=1)
        
        self.preview_text = scrolledtext.ScrolledText(preview_frame, height=15, wrap=tk.WORD)
        self.preview_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 操作按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(button_frame, text="保存提取内容", command=self.save_content).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="清除预览", command=self.clear_preview).pack(side=tk.LEFT)
        
        # 状态显示区域
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E))
        status_frame.columnconfigure(0, weight=1)
        
        ttk.Label(status_frame, textvariable=self.status_text, foreground="blue").grid(row=0, column=0, sticky=tk.W)
    
    def browse_file(self):
        """浏览并选择MD文件"""
        file_path = filedialog.askopenfilename(
            title="选择Markdown文件",
            filetypes=[("Markdown files", "*.md *.markdown"), ("All files", "*.*")]
        )
        
        if file_path:
            self.file_path.set(file_path)
            self.load_file_content()
    
    def load_file_content(self):
        """加载文件内容"""
        try:
            with open(self.file_path.get(), 'r', encoding='utf-8') as f:
                self.file_lines = f.readlines()
            
            total_lines = len(self.file_lines)
            self.status_text.set(f"文件已加载，共 {total_lines} 行")
            self.end_line.set(str(total_lines))
            
        except Exception as e:
            messagebox.showerror("错误", f"无法读取文件: {str(e)}")
            self.status_text.set("文件加载失败")
    
    def on_line_change(self, event=None):
        """行号输入变化时的处理"""
        # 这里可以添加实时预览功能，但为了性能考虑暂时不实现
        pass
    
    def preview_content(self):
        """预览要提取的内容"""
        if not self.file_lines:
            messagebox.showwarning("警告", "请先选择一个MD文件")
            return
        
        try:
            start = int(self.start_line.get())
            end = int(self.end_line.get())
            
            if start < 1 or end < 1:
                messagebox.showerror("错误", "行号必须大于0")
                return
            
            if start > end:
                messagebox.showerror("错误", "起始行不能大于结束行")
                return
            
            if start > len(self.file_lines) or end > len(self.file_lines):
                messagebox.showerror("错误", f"行号超出文件范围 (1-{len(self.file_lines)})")
                return
            
            # 提取内容 (转换为0基索引)
            extracted_lines = self.file_lines[start-1:end]
            extracted_content = ''.join(extracted_lines)
            
            # 显示预览
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, extracted_content)
            
            # 生成文件名预览
            filename = self.generate_filename(extracted_lines[0] if extracted_lines else "")
            self.status_text.set(f"预览完成，将保存为: {filename}")
            
        except ValueError:
            messagebox.showerror("错误", "请输入有效的行号")
        except Exception as e:
            messagebox.showerror("错误", f"预览失败: {str(e)}")
    
    def generate_filename(self, first_line):
        """根据第一行内容生成文件名"""
        if not first_line.strip():
            return "extracted_content.md"
        
        # 清理文件名：移除Markdown标记和特殊字符
        filename = first_line.strip()
        
        # 移除Markdown标题标记
        filename = re.sub(r'^#+\s*', '', filename)
        
        # 移除其他Markdown标记
        filename = re.sub(r'[*_`\[\](){}]', '', filename)
        
        # 替换不合法的文件名字符
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        
        # 限制长度并清理多余空格
        filename = ' '.join(filename.split())[:50]
        
        # 如果清理后为空，使用默认名称
        if not filename:
            return "extracted_content.md"
        
        return f"{filename}.md"
    
    def save_content(self):
        """保存提取的内容"""
        if not self.file_lines:
            messagebox.showwarning("警告", "请先选择一个MD文件")
            return
        
        content = self.preview_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("警告", "没有内容可保存，请先预览提取")
            return
        
        try:
            start = int(self.start_line.get())
            end = int(self.end_line.get())
            
            # 验证行号
            if start < 1 or end < 1 or start > end or start > len(self.file_lines) or end > len(self.file_lines):
                messagebox.showerror("错误", "行号设置无效")
                return
            
            # 获取原文件目录
            original_file = Path(self.file_path.get())
            output_dir = original_file.parent
            
            # 生成文件名
            first_line = self.file_lines[start-1] if self.file_lines else ""
            filename = self.generate_filename(first_line)
            output_path = output_dir / filename
            
            # 如果文件已存在，询问是否覆盖
            if output_path.exists():
                result = messagebox.askyesno("文件已存在", f"文件 '{filename}' 已存在，是否覆盖？")
                if not result:
                    return
            
            # 保存文件
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            messagebox.showinfo("成功", f"内容已保存到: {output_path}")
            self.status_text.set(f"保存成功: {filename}")
            
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")
    
    def clear_preview(self):
        """清除预览内容"""
        self.preview_text.delete(1.0, tk.END)
        self.status_text.set("预览已清除")


def main():
    root = tk.Tk()
    app = MDChopper(root)
    root.mainloop()


if __name__ == "__main__":
    main()
