"""
Markdown转PDF工具
将项目中的三个技术文档转换为PDF格式
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import re


class MarkdownToPDF:
    """Markdown转PDF转换器"""
    
    def __init__(self):
        # 注册中文字体
        self.register_fonts()
        
        # 创建样式
        self.styles = getSampleStyleSheet()
        self.create_custom_styles()
    
    def register_fonts(self):
        """注册中文字体"""
        font_paths = [
            'C:\\Windows\\Fonts\\simsun.ttc',  # 宋体
            'C:\\Windows\\Fonts\\simhei.ttf',  # 黑体
            'C:\\Windows\\Fonts\\simkai.ttf',  # 楷体
        ]
        
        font_names = ['SimSun', 'SimHei', 'SimKai']
        
        for font_name, font_path in zip(font_names, font_paths):
            try:
                if os.path.exists(font_path):
                    pdfmetrics.registerFont(TTFont(font_name, font_path))
                    print(f"成功注册字体: {font_name}")
            except Exception as e:
                print(f"注册字体 {font_name} 失败: {e}")
    
    def create_custom_styles(self):
        """创建自定义样式"""
        # 标题样式
        self.styles.add(ParagraphStyle(
            name='ChineseTitle',
            parent=self.styles['Title'],
            fontName='SimHei',
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=20,
            alignment=TA_CENTER
        ))
        
        # 一级标题
        self.styles.add(ParagraphStyle(
            name='ChineseHeading1',
            parent=self.styles['Heading1'],
            fontName='SimHei',
            fontSize=18,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12
        ))
        
        # 二级标题
        self.styles.add(ParagraphStyle(
            name='ChineseHeading2',
            parent=self.styles['Heading2'],
            fontName='SimHei',
            fontSize=14,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=10,
            spaceBefore=10
        ))
        
        # 三级标题
        self.styles.add(ParagraphStyle(
            name='ChineseHeading3',
            parent=self.styles['Heading3'],
            fontName='SimHei',
            fontSize=12,
            textColor=colors.HexColor('#7f8c8d'),
            spaceAfter=8,
            spaceBefore=8
        ))
        
        # 正文
        self.styles.add(ParagraphStyle(
            name='ChineseBody',
            parent=self.styles['BodyText'],
            fontName='SimSun',
            fontSize=10,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=6
        ))
        
        # 代码块
        self.styles.add(ParagraphStyle(
            name='ChineseCode',
            parent=self.styles['Code'],
            fontName='SimSun',
            fontSize=8,
            leading=10,
            leftIndent=20,
            backgroundColor=colors.HexColor('#f5f5f5'),
            borderColor=colors.HexColor('#e0e0e0'),
            borderWidth=1,
            borderPadding=5
        ))
        
        # 列表项
        self.styles.add(ParagraphStyle(
            name='ChineseBullet',
            parent=self.styles['BodyText'],
            fontName='SimSun',
            fontSize=10,
            leftIndent=20,
            spaceAfter=4
        ))
    
    def parse_markdown_line(self, line):
        """解析单行Markdown"""
        line = line.rstrip()
        
        # 空行
        if not line:
            return 'spacer', ''
        
        # 标题
        if line.startswith('# '):
            return 'h1', line[2:]
        elif line.startswith('## '):
            return 'h2', line[3:]
        elif line.startswith('### '):
            return 'h3', line[4:]
        elif line.startswith('#### '):
            return 'h3', line[5:]  # 四级标题当作三级处理
        
        # 代码块标记
        elif line.startswith('```'):
            return 'code_fence', line[3:]
        
        # 列表项
        elif line.startswith('- ') or line.startswith('* '):
            return 'bullet', line[2:]
        elif re.match(r'^\d+\.\s', line):
            return 'bullet', re.sub(r'^\d+\.\s', '', line)
        
        # 表格
        elif line.startswith('|'):
            return 'table_row', line
        
        # 普通文本
        else:
            return 'text', line
    
    def convert_to_pdf(self, md_file_path, pdf_file_path):
        """将Markdown文件转换为PDF"""
        print(f"\n正在转换: {md_file_path}")
        
        # 读取Markdown文件
        with open(md_file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # 创建PDF文档
        doc = SimpleDocTemplate(
            pdf_file_path,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # 构建内容
        story = []
        
        # 添加文档标题（从第一行获取）
        if lines and lines[0].startswith('# '):
            title = lines[0][2:].strip()
            story.append(Paragraph(title, self.styles['ChineseTitle']))
            story.append(Spacer(1, 20))
            lines = lines[1:]  # 跳过第一行
        
        # 解析内容
        in_code_block = False
        code_content = []
        table_rows = []
        in_table = False
        
        for line in lines:
            line_type, content = self.parse_markdown_line(line)
            
            # 代码块处理
            if line_type == 'code_fence':
                if in_code_block:
                    # 代码块结束
                    if code_content:
                        code_text = '\n'.join(code_content)
                        # 转义XML特殊字符
                        code_text = code_text.replace('&', '&amp;')
                        code_text = code_text.replace('<', '&lt;')
                        code_text = code_text.replace('>', '&gt;')
                        story.append(Paragraph(f'<pre>{code_text}</pre>', self.styles['ChineseCode']))
                        story.append(Spacer(1, 6))
                    code_content = []
                    in_code_block = False
                else:
                    # 代码块开始
                    in_code_block = True
                continue
            
            if in_code_block:
                code_content.append(line.rstrip())
                continue
            
            # 表格处理
            if line_type == 'table_row':
                if '---' in content:  # 跳过分隔行
                    continue
                
                cells = [cell.strip() for cell in content.split('|')[1:-1]]
                if cells:
                    table_rows.append(cells)
                    in_table = True
                continue
            else:
                if in_table and table_rows:
                    # 表格结束，创建表格
                    try:
                        table = Table(table_rows)
                        table.setStyle(TableStyle([
                            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                            ('FONTNAME', (0, 0), (-1, 0), 'SimHei'),
                            ('FONTSIZE', (0, 0), (-1, 0), 9),
                            ('FONTNAME', (0, 1), (-1, -1), 'SimSun'),
                            ('FONTSIZE', (0, 1), (-1, -1), 8),
                            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
                        ]))
                        story.append(table)
                        story.append(Spacer(1, 10))
                    except Exception as e:
                        print(f"创建表格失败: {e}")
                    table_rows = []
                    in_table = False
            
            # 其他内容处理
            if line_type == 'spacer':
                story.append(Spacer(1, 6))
            
            elif line_type == 'h1':
                story.append(PageBreak())  # 一级标题前分页
                story.append(Paragraph(content, self.styles['ChineseHeading1']))
            
            elif line_type == 'h2':
                story.append(Paragraph(content, self.styles['ChineseHeading2']))
            
            elif line_type == 'h3':
                story.append(Paragraph(content, self.styles['ChineseHeading3']))
            
            elif line_type == 'bullet':
                story.append(Paragraph(f'• {content}', self.styles['ChineseBullet']))
            
            elif line_type == 'text':
                if content.strip():
                    # 转义XML特殊字符
                    content = content.replace('&', '&amp;')
                    content = content.replace('<', '&lt;')
                    content = content.replace('>', '&gt;')
                    story.append(Paragraph(content, self.styles['ChineseBody']))
        
        # 构建PDF
        try:
            doc.build(story)
            print(f"✓ 成功生成: {pdf_file_path}")
            return True
        except Exception as e:
            print(f"✗ 生成失败: {e}")
            return False


def main():
    """主函数"""
    print("=" * 60)
    print("Markdown 转 PDF 工具")
    print("=" * 60)
    
    # 创建转换器
    converter = MarkdownToPDF()
    
    # 定义要转换的文件
    files_to_convert = [
        ("客户端技术文档.md", "客户端技术文档.pdf"),
        ("服务端技术文档.md", "服务端技术文档.pdf"),
        ("系统工作原理分析文档.md", "系统工作原理分析文档.pdf")
    ]
    
    # 工作目录
    work_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 转换文件
    success_count = 0
    for md_file, pdf_file in files_to_convert:
        md_path = os.path.join(work_dir, md_file)
        pdf_path = os.path.join(work_dir, pdf_file)
        
        if os.path.exists(md_path):
            if converter.convert_to_pdf(md_path, pdf_path):
                success_count += 1
        else:
            print(f"✗ 文件不存在: {md_path}")
    
    print("\n" + "=" * 60)
    print(f"转换完成! 成功: {success_count}/{len(files_to_convert)}")
    print("=" * 60)


if __name__ == '__main__':
    main()
