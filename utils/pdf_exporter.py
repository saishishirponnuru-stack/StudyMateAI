import os
import tempfile
from fpdf import FPDF

class StudyMatePDF(FPDF):
    def __init__(self, orientation='P', unit='mm', format='A4'):
        super().__init__(orientation=orientation, unit=unit, format=format)
        self.set_margins(20, 20, 20)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        # Draw a top aesthetic purple border
        self.set_fill_color(124, 58, 237) # Primary Purple #7C3AED
        self.rect(0, 0, 210, 4, 'F')
        
        self.set_font('Helvetica', 'B', 8)
        self.set_text_color(156, 163, 175) # Slate 400
        self.cell(0, 10, 'STUDYMATEAI  |  YOUR PERSONAL AI LEARNING COMPANION', 0, 1, 'L')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(156, 163, 175)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def clean_text_for_pdf(text):
    """Ensure text only contains characters supported by basic FPDF Helvetica font."""
    # Replace common unicode symbols that crash default PDF fonts
    replacements = {
        '\u201c': '"', '\u201d': '"', '\u2018': "'", '\u2019': "'",
        '\u2013': '-', '\u2014': '-', '\u2022': '*', '\u2192': '->',
        '\u00b0': ' degrees ', '\u2264': '<=', '\u2265': '>=',
        '\u00e9': 'e', '\u00e1': 'a', '\u00ed': 'i', '\u00f3': 'o',
        '\u00fa': 'u', '\u00f1': 'n', '\u2026': '...'
    }
    for search, replace in replacements.items():
        text = text.replace(search, replace)
    # Encode/decode to ignore other strange characters
    return text.encode('latin-1', 'ignore').decode('latin-1')

def generate_notes_pdf(title, markdown_content):
    """Exports generated markdown notes to a polished PDF document."""
    pdf = StudyMatePDF()
    pdf.add_page()
    
    # Subject Title Block
    pdf.set_font('Helvetica', 'B', 20)
    pdf.set_text_color(31, 41, 55) # Slate 800
    pdf.set_x(20)
    pdf.multi_cell(170, 10, clean_text_for_pdf(title))
    pdf.ln(8)
    
    lines = markdown_content.split('\n')
    pdf.set_font('Helvetica', '', 10.5)
    pdf.set_text_color(75, 85, 99) # Slate 600
    
    for line in lines:
        line = line.strip()
        if not line:
            pdf.ln(4)
            continue
            
        # Parse horizontal dividers/rules (like ---, ===, ___ )
        if all(c in ('-', '_', '=', '*') for c in line) and len(line) >= 3:
            pdf.ln(2)
            y = pdf.get_y()
            pdf.set_draw_color(226, 232, 240) # Slate 200
            pdf.line(20, y, 190, y)
            pdf.ln(2)
            continue
            
        # Parse titles
        if line.startswith('# '):
            pdf.ln(6)
            pdf.set_font('Helvetica', 'B', 16)
            pdf.set_text_color(31, 41, 55)
            pdf.set_x(20)
            pdf.multi_cell(170, 8, clean_text_for_pdf(line[2:]))
            pdf.set_font('Helvetica', '', 10.5)
            pdf.set_text_color(75, 85, 99)
        elif line.startswith('## '):
            pdf.ln(5)
            pdf.set_font('Helvetica', 'B', 13)
            pdf.set_text_color(124, 58, 237) # Purple
            pdf.set_x(20)
            pdf.multi_cell(170, 7, clean_text_for_pdf(line[3:]))
            pdf.set_font('Helvetica', '', 10.5)
            pdf.set_text_color(75, 85, 99)
        elif line.startswith('### '):
            pdf.ln(4)
            pdf.set_font('Helvetica', 'B', 11)
            pdf.set_text_color(17, 24, 39)
            pdf.set_x(20)
            pdf.multi_cell(170, 6, clean_text_for_pdf(line[4:]))
            pdf.set_font('Helvetica', '', 10.5)
            pdf.set_text_color(75, 85, 99)
        elif line.startswith('- ') or line.startswith('* '):
            pdf.set_font('Helvetica', '', 10.5)
            pdf.set_x(25) # indent bullet slightly
            pdf.multi_cell(165, 6, f"*  {clean_text_for_pdf(line[2:])}")
        else:
            # Clean and write normal paragraph line
            # Handle inline markdown bold markers (strip them for PDF rendering simplicity)
            cleaned_line = line.replace('**', '').replace('__', '')
            pdf.set_x(20)
            pdf.multi_cell(170, 6, clean_text_for_pdf(cleaned_line))
            
    temp_dir = tempfile.gettempdir()
    safe_title = "".join(x for x in title if x.isalnum() or x in (' ', '_')).replace(' ', '_')
    pdf_path = os.path.join(temp_dir, f"{safe_title}_Notes.pdf")
    pdf.output(pdf_path)
    return pdf_path

def generate_quiz_pdf(title, quiz_questions):
    """Generates a study sheet of questions with spacing for practice answers."""
    pdf = StudyMatePDF()
    pdf.add_page()
    
    # Header Block
    pdf.set_font('Helvetica', 'B', 20)
    pdf.set_text_color(31, 41, 55)
    pdf.set_x(20)
    pdf.cell(170, 10, clean_text_for_pdf(title), 0, 1)
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_text_color(124, 58, 237)
    pdf.set_x(20)
    pdf.cell(170, 6, 'QUIZ & EVALUATION WORKSHEET', 0, 1)
    pdf.ln(10)
    
    for i, q in enumerate(quiz_questions):
        # Avoid orphan questions by checking remaining space
        if pdf.get_y() > 250:
            pdf.add_page()
            
        q_num = i + 1
        pdf.set_font('Helvetica', 'B', 11)
        pdf.set_text_color(17, 24, 39)
        
        q_text = f"Q{q_num}. {q.get('question', '')}"
        pdf.set_x(20)
        pdf.multi_cell(170, 6, clean_text_for_pdf(q_text))
        
        q_type = q.get('type', 'mcq').lower()
        if q_type == 'mcq' and q.get('options'):
            pdf.set_font('Helvetica', '', 10)
            pdf.set_text_color(75, 85, 99)
            pdf.ln(2)
            
            # Show options as checkboxes
            for opt in q['options']:
                pdf.set_x(30)
                pdf.cell(160, 6, f"[  ]  {clean_text_for_pdf(opt)}", 0, 1)
            pdf.ln(4)
        else:
            # Provide lines for writing short/long answers
            pdf.ln(4)
            pdf.set_fill_color(248, 250, 252) # Light slate background for answer area
            pdf.set_draw_color(226, 232, 240)
            pdf.set_x(20)
            pdf.rect(pdf.get_x(), pdf.get_y(), 170, 25, 'FD')
            pdf.set_y(pdf.get_y() + 25)
            pdf.ln(6)
            
    temp_dir = tempfile.gettempdir()
    safe_title = "".join(x for x in title if x.isalnum() or x in (' ', '_')).replace(' ', '_')
    pdf_path = os.path.join(temp_dir, f"{safe_title}_Quiz.pdf")
    pdf.output(pdf_path)
    return pdf_path

def generate_flashcards_pdf(note_title, flashcards):
    """Generates printout-ready flashcard sheets with grids."""
    pdf = StudyMatePDF()
    pdf.add_page()
    
    # Title
    pdf.set_font('Helvetica', 'B', 18)
    pdf.set_text_color(31, 41, 55)
    pdf.cell(0, 10, f"Flashcards: {clean_text_for_pdf(note_title)}", 0, 1)
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(156, 163, 175)
    pdf.cell(0, 5, 'Cut along the dotted lines, fold in the middle, and glue together.', 0, 1)
    pdf.ln(10)
    
    # Render cards as blocks
    card_width = 80
    card_height = 50
    spacing = 10
    
    x_start = 20
    y_start = 30
    
    pdf.set_draw_color(124, 58, 237) # Purple borders
    pdf.set_fill_color(255, 255, 255)
    
    for i, fc in enumerate(flashcards):
        # We can fit 4 cards per page (2 rows, 2 columns)
        page_card_idx = i % 4
        
        if i > 0 and page_card_idx == 0:
            pdf.add_page()
            
        col = page_card_idx % 2
        row = page_card_idx // 2
        
        x = x_start + col * (card_width + spacing)
        y = y_start + row * (card_height + spacing)
        
        # Front of card (Question)
        pdf.rect(x, y, card_width, card_height)
        pdf.set_xy(x + 5, y + 5)
        pdf.set_font('Helvetica', 'B', 10)
        pdf.set_text_color(124, 58, 237)
        pdf.cell(0, 5, f"CARD {i+1} - FRONT", 0, 1)
        pdf.set_xy(x + 5, y + 12)
        pdf.set_font('Helvetica', '', 9.5)
        pdf.set_text_color(55, 65, 81)
        # multi_cell within card bounds
        pdf.multi_cell(card_width - 10, 4.5, clean_text_for_pdf(fc.get('question', '')))
        
        # Back of card (Answer) - drawn adjacent to front for folding, or next page?
        # Let's draw it as a dotted card underneath or next page.
        # Alternatively, we just display Front & Back stacked vertically on the page
        # Stacked design: Card top half is Front, bottom half is Back
        # Let's redraw card layout: Double height, line in middle.
        # This is extremely easy to fold!
        
    # To keep code clean and simple, we'll write them in a table-like layout
    pdf.set_y(30)
    for i, fc in enumerate(flashcards):
        if pdf.get_y() > 230:
            pdf.add_page()
            
        # Draw double height card for folding
        x = pdf.get_x()
        y = pdf.get_y()
        
        # Card outline
        pdf.set_draw_color(203, 213, 225) # Slate 300
        pdf.set_fill_color(248, 250, 252) # Slate 50
        pdf.rect(x, y, 170, 45, 'DF')
        
        # Inner fold line
        pdf.set_draw_color(124, 58, 237) # Purple fold line
        pdf.line(x + 85, y, x + 85, y + 45)
        
        # Front Text (Left half)
        pdf.set_xy(x + 4, y + 4)
        pdf.set_font('Helvetica', 'B', 9)
        pdf.set_text_color(124, 58, 237)
        pdf.cell(75, 4, f"FRONT", 0, 1)
        pdf.set_xy(x + 4, y + 10)
        pdf.set_font('Helvetica', '', 9)
        pdf.set_text_color(17, 24, 39)
        pdf.multi_cell(77, 4, clean_text_for_pdf(fc.get('question', '')))
        
        # Back Text (Right half)
        pdf.set_xy(x + 89, y + 4)
        pdf.set_font('Helvetica', 'B', 9)
        pdf.set_text_color(34, 197, 94) # Success green
        pdf.cell(75, 4, f"BACK (ANSWER)", 0, 1)
        pdf.set_xy(x + 89, y + 10)
        pdf.set_font('Helvetica', '', 9)
        pdf.set_text_color(55, 65, 81)
        pdf.multi_cell(77, 4, clean_text_for_pdf(fc.get('answer', '')))
        
        pdf.set_y(y + 45 + 8) # spacing
        
    temp_dir = tempfile.gettempdir()
    safe_title = "".join(x for x in note_title if x.isalnum() or x in (' ', '_')).replace(' ', '_')
    pdf_path = os.path.join(temp_dir, f"{safe_title}_Flashcards.pdf")
    pdf.output(pdf_path)
    return pdf_path

def generate_study_plan_pdf(plan_data):
    """Generates a checklist schedule PDF of study tasks and daily revision schedules."""
    pdf = StudyMatePDF()
    pdf.add_page()
    
    # Title Block
    pdf.set_font('Helvetica', 'B', 20)
    pdf.set_text_color(31, 41, 55)
    pdf.set_x(20)
    pdf.cell(170, 10, 'Personal Study Schedule', 0, 1)
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_text_color(124, 58, 237)
    pdf.set_x(20)
    pdf.cell(170, 6, f"TARGET EXAM DATE: {plan_data.get('exam_date', 'N/A')}", 0, 1)
    pdf.ln(8)
    
    # Weekly Goals Section
    pdf.set_font('Helvetica', 'B', 13)
    pdf.set_text_color(17, 24, 39)
    pdf.set_x(20)
    pdf.cell(170, 8, 'Key Weekly Goals', 0, 1)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(75, 85, 99)
    
    for goal in plan_data.get('weekly_goals', []):
        pdf.set_x(30)
        pdf.cell(160, 6, f"[  ]  {clean_text_for_pdf(goal)}", 0, 1)
    pdf.ln(6)
    
    # Revision Phases
    pdf.set_font('Helvetica', 'B', 13)
    pdf.set_text_color(17, 24, 39)
    pdf.set_x(20)
    pdf.cell(170, 8, 'Revision & Study Milestones', 0, 1)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(75, 85, 99)
    
    for step in plan_data.get('revision_plan', []):
        pdf.set_x(30)
        pdf.cell(160, 6, f"*  {clean_text_for_pdf(step)}", 0, 1)
    pdf.ln(6)
    
    # Daily Schedule Section
    pdf.set_font('Helvetica', 'B', 13)
    pdf.set_text_color(17, 24, 39)
    pdf.set_x(20)
    pdf.cell(170, 8, 'Day-by-Day Agenda', 0, 1)
    pdf.ln(4)
    
    for day_item in plan_data.get('daily_schedule', []):
        if pdf.get_y() > 240:
            pdf.add_page()
            
        pdf.set_font('Helvetica', 'B', 10.5)
        pdf.set_text_color(124, 58, 237)
        pdf.set_x(20)
        pdf.cell(170, 6, clean_text_for_pdf(day_item.get('day', '')), 0, 1)
        
        pdf.set_font('Helvetica', '', 9.5)
        pdf.set_text_color(75, 85, 99)
        
        for task in day_item.get('tasks', []):
            time_str = task.get('time', 'Session')
            sub = task.get('subject', 'General')
            topic = task.get('topic', 'Study')
            
            pdf.set_x(30)
            task_str = f"{time_str} - {sub}: {topic}"
            pdf.multi_cell(160, 5, f"[  ]  {clean_text_for_pdf(task_str)}")
        pdf.ln(3)
        
    temp_dir = tempfile.gettempdir()
    pdf_path = os.path.join(temp_dir, "Study_Plan_Schedule.pdf")
    pdf.output(pdf_path)
    return pdf_path
