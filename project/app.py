import webbrowser
from threading import Timer
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from models import Instructor, Proctor, ExamSchedule
from excel_manager import ExcelManager
from service import AssignmentService

app = Flask(__name__)
app.secret_key = "vju_oop_project_secret"

ALL_PROCTORS = []     
ALL_SCHEDULES = []    
SYSTEM_WARNINGS = [] 
IS_ASSIGNED_SUCCESSFULLY = False  

@app.route('/')
def home():
    return render_template('index.html', 
                           proctors_count=len(ALL_PROCTORS), 
                           schedules_count=len(ALL_SCHEDULES),
                           proctors_list=ALL_PROCTORS,
                           schedules_list=ALL_SCHEDULES,
                           warnings=SYSTEM_WARNINGS,
                           is_assigned=IS_ASSIGNED_SUCCESSFULLY)

@app.route('/import-proctors-excel', methods=['POST'])
def import_proctors_excel():
    global ALL_PROCTORS
    if 'proctor_file' not in request.files:
        flash("File upload error!", "danger")
        return redirect(url_for('home'))
    
    file = request.files['proctor_file']
    if file.filename == '':
        flash("No file selected!", "danger")
        return redirect(url_for('home'))
    
    try:
        danh_sach = ExcelManager.import_can_bo(file)
        count = 0
        for cb in danh_sach:
            if not any(x.id == cb.id for x in ALL_PROCTORS):
                ALL_PROCTORS.append(cb)
                count += 1
        flash(f"Successfully imported {count} proctors from Excel.", "success")
    except Exception as e:
        flash(f"Error parsing proctor Excel file: {e}", "danger")
    return redirect(url_for('home'))

@app.route('/import-schedules-excel', methods=['POST'])
def import_schedules_excel():
    global ALL_SCHEDULES
    if 'schedule_file' not in request.files:
        flash("File upload error!", "danger")
        return redirect(url_for('home'))
        
    file = request.files['schedule_file']
    if file.filename == '':
        flash("No file selected!", "danger")
        return redirect(url_for('home'))
        
    try:
        danh_sach = ExcelManager.import_lich_thi(file)
        count = 0
        for s in danh_sach:
            if not any(x.class_code == s.class_code for x in ALL_SCHEDULES):
                ALL_SCHEDULES.append(s)
                count += 1
        flash(f"Successfully imported {count} exam schedules from Excel.", "success")
    except Exception as e:
        flash(f"Error parsing schedule Excel file: {e}", "danger")
    return redirect(url_for('home'))

@app.route('/run-auto-assignment', methods=['POST'])
def run_auto_assignment():
    global SYSTEM_WARNINGS, IS_ASSIGNED_SUCCESSFULLY
    if not ALL_PROCTORS or not ALL_SCHEDULES:
        flash("Cannot assign! Data lists are empty.", "danger")
        return redirect(url_for('home'))
    try:
        for s in ALL_SCHEDULES: 
            s.assigned_proctors = []
        SYSTEM_WARNINGS = AssignmentService.auto_assign(ALL_SCHEDULES, ALL_PROCTORS)
        
        IS_ASSIGNED_SUCCESSFULLY = True
        
        if SYSTEM_WARNINGS: 
            flash("Assignment completed with system warnings!", "warning")
        else: 
            flash("Algorithm executed successfully! All slots are fully assigned.", "success")
    except Exception as e: 
        flash(f"Algorithm error: {e}", "danger")
    return redirect(url_for('home'))

@app.route('/export-results', methods=['GET'])
def export_results():
    if not ALL_SCHEDULES: 
        return redirect(url_for('home'))
    try:
        file_name = "Ket_Qua_Phan_Cong.xlsx"
        ExcelManager.export_ket_qua_phan_cong(ALL_SCHEDULES, file_name)
        return send_file(file_name, as_attachment=True)
    except Exception as e: 
        flash(f"Export error: {e}", "danger")
        return redirect(url_for('home'))

@app.route('/export-finance', methods=['GET'])
def export_finance():
    if not ALL_SCHEDULES or not ALL_PROCTORS: 
        return redirect(url_for('home'))
    try:
        file_name = "Thong_Ke_Kinh_Phi.xlsx"
        ExcelManager.export_thong_ke_kinh_phi(ALL_SCHEDULES, ALL_PROCTORS, file_name)
        return send_file(file_name, as_attachment=True)
    except Exception as e: 
        flash(f"Export error: {e}", "danger")
        return redirect(url_for('home'))

@app.route('/add-proctor-manual', methods=['POST'])
def add_proctor_manual():
    global ALL_PROCTORS
    p_id, name, phone, email, loai, info = request.form.get('p_id').strip(), request.form.get('name').strip(), request.form.get('phone').strip(), request.form.get('email').strip(), request.form.get('loai_cb'), request.form.get('thong_tin_them').strip()
    if any(x.id == p_id for x in ALL_PROCTORS): 
        return redirect(url_for('home'))
    if loai == "Giảng viên": 
        ALL_PROCTORS.append(Instructor(p_id, name, phone, email, info))
    else: 
        ALL_PROCTORS.append(Proctor(p_id, name, phone, email, info))
    return redirect(url_for('home'))

@app.route('/add-schedule-manual', methods=['POST'])
def add_schedule_manual():
    global ALL_SCHEDULES
    c_code, s_name, date, slot, room, count = request.form.get('class_code').strip(), request.form.get('subject_name').strip(), request.form.get('date').strip(), int(request.form.get('slot')), request.form.get('room').strip(), int(request.form.get('student_count'))
    if any(x.class_code == c_code for x in ALL_SCHEDULES): 
        return redirect(url_for('home'))
    ALL_SCHEDULES.append(ExamSchedule(c_code, s_name, date, slot, room, count))
    return redirect(url_for('home'))

@app.route('/delete-proctor/<string:p_id>')
def delete_proctor(p_id):
    global ALL_PROCTORS
    ALL_PROCTORS = [x for x in ALL_PROCTORS if x.id != p_id]
    return redirect(url_for('home'))

@app.route('/delete-schedule/<string:class_code>')
def delete_schedule(class_code):
    global ALL_SCHEDULES
    ALL_SCHEDULES = [x for x in ALL_SCHEDULES if x.class_code != class_code]
    return redirect(url_for('home'))

def open_browser(): 
    webbrowser.open_new("http://127.0.0.1:5000/")
    
if __name__ == '__main__':
    Timer(1.5, open_browser).start()
    app.run(port=5000, debug=False)