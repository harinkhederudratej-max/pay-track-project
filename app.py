from flask import Flask, request, jsonify, render_template_string
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB = Path(__file__).with_name("paytrack.db")

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PayTrack | Employee Payroll Management</title>
<style>
:root{--navy:#14243b;--blue:#2864dc;--bg:#f4f7fb;--muted:#718096;--line:#e5eaf2;--green:#15956b;--red:#d84a55}
*{box-sizing:border-box}body{margin:0;font-family:Inter,Segoe UI,Arial,sans-serif;background:var(--bg);color:#1e293b}
header{background:var(--navy);color:white;padding:20px max(22px,calc((100% - 1180px)/2));display:flex;align-items:center;justify-content:space-between;gap:16px}
.brand{font-size:21px;font-weight:800;letter-spacing:.2px}.brand span{color:#7eb0ff}.tag{font-size:12px;color:#c5d2e3;margin-top:4px}
header .month{font-size:13px;color:#d9e4f2}
main{max-width:1180px;margin:28px auto;padding:0 20px}
.welcome{display:flex;justify-content:space-between;align-items:end;gap:16px;margin-bottom:22px}.welcome h1{font-size:26px;margin:0 0 6px}.welcome p{margin:0;color:var(--muted);font-size:14px}
button{border:0;border-radius:9px;padding:11px 15px;font-weight:700;cursor:pointer;font-size:13px}.primary{background:var(--blue);color:white}.secondary{background:#edf3ff;color:#2457bb}.danger{background:#fff0f1;color:var(--red)}button:hover{filter:brightness(.97)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:20px}.stat,.panel{background:white;border:1px solid var(--line);border-radius:14px;box-shadow:0 3px 12px #172b4d08}.stat{padding:18px}.stat small{color:var(--muted);font-weight:600}.stat strong{display:block;font-size:24px;margin-top:9px}.stat em{font-style:normal;font-size:11px;color:var(--green)}
.layout{display:grid;grid-template-columns: minmax(0,1.35fr) minmax(300px,.85fr);gap:18px}.panel{padding:20px;margin-bottom:18px}.panel-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:16px}.panel h2{font-size:17px;margin:0}.sub{color:var(--muted);font-size:12px;margin-top:5px}
label{display:block;font-size:12px;font-weight:700;color:#536174;margin-bottom:6px}input,select{width:100%;border:1px solid #dce3ed;border-radius:8px;padding:11px 12px;font:inherit;font-size:13px;outline:none;background:#fff}input:focus,select:focus{border-color:#7da5f5;box-shadow:0 0 0 3px #2864dc18}
.formgrid{display:grid;grid-template-columns:1fr 1fr;gap:13px}.field.full{grid-column:1/-1}.calc{background:#f4f7ff;border:1px solid #e0e9ff;border-radius:10px;padding:13px;margin:14px 0}.calcrow{display:flex;justify-content:space-between;font-size:13px;margin:6px 0;color:#58677c}.calcrow.total{border-top:1px solid #d9e3f7;padding-top:10px;margin-top:10px;font-weight:800;color:#18345f;font-size:17px}
.actions{display:flex;gap:9px;flex-wrap:wrap}.tablewrap{overflow-x:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:12px}th{text-align:left;color:#7a8798;font-size:11px;padding:11px 9px;border-bottom:1px solid var(--line)}td{padding:13px 9px;border-bottom:1px solid #f0f2f6}tbody tr:last-child td{border-bottom:0}.pill{background:#e9f8f2;color:#14845e;padding:5px 8px;border-radius:20px;font-weight:700;font-size:10px}.empty{text-align:center;padding:28px;color:#8793a4}
.reportline{display:flex;justify-content:space-between;padding:11px 0;border-bottom:1px solid #eef1f5;font-size:13px}.reportline:last-child{border:0}.reportline b{color:#203653}.hint{font-size:11px;color:#8a96a6;line-height:1.5;margin-top:12px}
.toast{position:fixed;bottom:20px;right:20px;background:#14243b;color:white;padding:12px 16px;border-radius:9px;box-shadow:0 8px 25px #0002;display:none;font-size:13px}
@media(max-width:850px){.stats{grid-template-columns:repeat(2,1fr)}.layout{grid-template-columns:1fr}.welcome{align-items:start;flex-direction:column}}
@media(max-width:480px){header{align-items:flex-start;flex-direction:column}.stats{gap:9px}.stat{padding:13px}.stat strong{font-size:20px}.formgrid{grid-template-columns:1fr}.field.full{grid-column:auto}.panel{padding:15px}main{margin-top:20px}}
</style>
</head>
<body>
<header><div><div class="brand">Pay<span>Track</span></div><div class="tag">EMPLOYEE PAYROLL MANAGEMENT SYSTEM</div></div><div class="month" id="today"></div></header>
<main>
<section class="welcome"><div><h1>Payroll Dashboard</h1><p>Manage employee salary records and monthly payroll in one place.</p></div><button class="secondary" onclick="exportCSV()">↓ Export CSV</button></section>
<section class="stats">
<div class="stat"><small>Total Employees</small><strong id="employeeCount">0</strong><em>Saved payroll records</em></div>
<div class="stat"><small>Net Payroll</small><strong id="netTotal">₹0</strong><em>Selected month</em></div>
<div class="stat"><small>Average Salary</small><strong id="avgSalary">₹0</strong><em>Per employee</em></div>
<div class="stat"><small>Highest Salary</small><strong id="maxSalary">₹0</strong><em>Selected month</em></div>
</section>
<section class="layout">
<div>
<div class="panel">
<div class="panel-head"><div><h2>Add Employee Payroll</h2><div class="sub">Enter employee and salary details</div></div></div>
<form id="payrollForm">
<div class="formgrid">
<div class="field"><label for="empId">EMPLOYEE ID</label><input id="empId" required placeholder="e.g. EMP101"></div>
<div class="field"><label for="name">EMPLOYEE NAME</label><input id="name" required placeholder="Full name"></div>
<div class="field"><label for="month">PAYROLL MONTH</label><input id="month" type="month" required></div>
<div class="field"><label for="basic">BASIC SALARY (₹)</label><input id="basic" type="number" min="0" step="0.01" required placeholder="25000"></div>
<div class="field"><label for="allowance">ALLOWANCES (₹)</label><input id="allowance" type="number" min="0" step="0.01" value="0" required></div>
<div class="field"><label for="deduction">DEDUCTIONS (₹)</label><input id="deduction" type="number" min="0" step="0.01" value="0" required></div>
</div>
<div class="calc"><div class="calcrow"><span>Gross salary</span><b id="gross">₹0.00</b></div><div class="calcrow"><span>Total deductions</span><b id="deductView">₹0.00</b></div><div class="calcrow total"><span>Net salary</span><b id="net">₹0.00</b></div></div>
<div class="actions"><button class="primary" type="submit">＋ Save Payroll</button><button class="secondary" type="reset">Clear Form</button></div>
</form>
</div>
<div class="panel">
<div class="panel-head"><div><h2>Employee Records</h2><div class="sub">Saved payroll entries</div></div><select id="filterMonth" style="max-width:150px" aria-label="Filter by month"></select></div>
<div class="tablewrap"><table><thead><tr><th>EMPLOYEE</th><th>MONTH</th><th>BASIC</th><th>ALLOW.</th><th>DEDUCT.</th><th>NET PAY</th><th></th></tr></thead><tbody id="records"><tr><td colspan="7" class="empty">No records yet. Add an employee payroll above.</td></tr></tbody></table></div>
</div>
</div>
<aside>
<div class="panel"><div class="panel-head"><div><h2>Monthly Summary</h2><div class="sub">Payroll overview by month</div></div></div><label for="reportMonth">SELECT MONTH</label><input type="month" id="reportMonth"><div style="margin-top:12px"><div class="reportline"><span>Employees paid</span><b id="rCount">0</b></div><div class="reportline"><span>Total basic salary</span><b id="rBasic">₹0</b></div><div class="reportline"><span>Total allowances</span><b id="rAllow">₹0</b></div><div class="reportline"><span>Total deductions</span><b id="rDeduct">₹0</b></div><div class="reportline"><span>Total net payroll</span><b id="rNet">₹0</b></div></div><p class="hint">Net Salary = Basic Salary + Allowances − Deductions. Data is saved in this browser on this device.</p></div>
<div class="panel"><div class="panel-head"><div><h2>Project Information</h2><div class="sub">Python mini-project web interface concept</div></div></div><div class="reportline"><span>Project</span><b>PayTrack</b></div><div class="reportline"><span>Technology</span><b>HTML, CSS, JavaScript</b></div><div class="reportline"><span>Storage</span><b>Browser Local Storage</b></div><div class="reportline"><span>Purpose</span><b>Payroll management</b></div><button class="danger" style="width:100%;margin-top:14px" onclick="clearAll()">Clear All Records</button></div>
</aside>
</section>
</main><div class="toast" id="toast"></div>

<script>
const $=id=>document.getElementById(id);
const today=new Date(), currentMonth=today.toISOString().slice(0,7);
$("today").textContent=today.toLocaleDateString("en-IN",{weekday:"short",day:"numeric",month:"short",year:"numeric"});
$("month").value=currentMonth;$("reportMonth").value=currentMonth;
let records=[];
const money=n=>"₹"+Number(n||0).toLocaleString("en-IN",{minimumFractionDigits:2,maximumFractionDigits:2});
function notify(msg){$("toast").textContent=msg;$("toast").style.display="block";setTimeout(()=>$("toast").style.display="none",2500)}
function amounts(){let b=Number($("basic").value)||0,a=Number($("allowance").value)||0,d=Number($("deduction").value)||0;$("gross").textContent=money(b+a);$("deductView").textContent=money(d);$("net").textContent=money(b+a-d)}
["basic","allowance","deduction"].forEach(id=>$(id).addEventListener("input",amounts));
async function loadRecords(){const res=await fetch("/api/records");records=await res.json();render()}
$("payrollForm").addEventListener("submit",async e=>{
 e.preventDefault();
 let id=$("empId").value.trim(),name=$("name").value.trim(),month=$("month").value,
 basic=Number($("basic").value),allowance=Number($("allowance").value),deduction=Number($("deduction").value);
 if(!id||!name||!month||[basic,allowance,deduction].some(x=>!Number.isFinite(x)||x<0)){notify("Please enter valid details and non-negative amounts.");return}
 if(deduction>basic+allowance){notify("Deductions cannot exceed gross salary.");return}
 const res=await fetch("/api/records",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id,name,month,basic,allowance,deduction})});
 const data=await res.json();if(!res.ok){notify(data.error);return}
 await loadRecords();$("payrollForm").reset();$("month").value=currentMonth;amounts();notify("Payroll record saved successfully.")
});
function filtered(){let m=$("filterMonth").value;return records.filter(r=>!m||r.month===m)}
function render(){
 let months=[...new Set(records.map(r=>r.month))].sort().reverse(),selected=$("filterMonth").value;
 $("filterMonth").innerHTML='<option value="">All months</option>'+months.map(m=>`<option value="${m}">${m}</option>`).join("");
 $("filterMonth").value=months.includes(selected)?selected:"";
 let rows=filtered();
 $("records").innerHTML=rows.length?rows.map(r=>`<tr><td><b>${escapeHtml(r.name)}</b><br><span style="color:#8793a4">${escapeHtml(r.id)}</span></td><td>${r.month}</td><td>${money(r.basic)}</td><td>${money(r.allowance)}</td><td>${money(r.deduction)}</td><td><span class="pill">${money(r.net)}</span></td><td><button class="danger" onclick="removeRecord('${encodeURIComponent(r.id)}','${r.month}')">Delete</button></td></tr>`).join(""):'<tr><td colspan="7" class="empty">No records found for this selection.</td></tr>';
 let month=$("reportMonth").value,rs=records.filter(r=>r.month===month),nets=rs.map(r=>r.net),sum=nets.reduce((a,b)=>a+b,0);
 $("employeeCount").textContent=rs.length;$("netTotal").textContent=money(sum);$("avgSalary").textContent=money(rs.length?sum/rs.length:0);$("maxSalary").textContent=money(nets.length?Math.max(...nets):0);
 $("rCount").textContent=rs.length;$("rBasic").textContent=money(rs.reduce((s,r)=>s+r.basic,0));$("rAllow").textContent=money(rs.reduce((s,r)=>s+r.allowance,0));$("rDeduct").textContent=money(rs.reduce((s,r)=>s+r.deduction,0));$("rNet").textContent=money(sum)
}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
async function removeRecord(id,month){if(confirm("Delete this payroll record?")){await fetch("/api/records/"+encodeURIComponent(decodeURIComponent(id))+"/"+month,{method:"DELETE"});await loadRecords();notify("Record deleted.")}}
async function clearAll(){if(confirm("Delete all saved payroll records?")){await fetch("/api/clear",{method:"POST"});await loadRecords();notify("All records cleared.")}}
function exportCSV(){if(!records.length){notify("There are no records to export.");return}let cols=["id","name","month","basic","allowance","deduction","net"],csv=[["Employee ID","Name","Month","Basic Salary","Allowances","Deductions","Net Salary"],...records.map(r=>cols.map(c=>r[c]))].map(row=>row.map(v=>'"'+String(v).replace(/"/g,'""')+'"').join(",")).join("
");let blob=new Blob([csv],{type:"text/csv;charset=utf-8;"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="payroll_records.csv";a.click();URL.revokeObjectURL(url)}
$("filterMonth").addEventListener("change",render);$("reportMonth").addEventListener("change",render);
loadRecords();amounts();
</script>

</body></html>"""

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("""
        CREATE TABLE IF NOT EXISTS payroll (
            id TEXT NOT NULL, name TEXT NOT NULL, month TEXT NOT NULL,
            basic REAL NOT NULL, allowance REAL NOT NULL,
            deduction REAL NOT NULL, net REAL NOT NULL,
            PRIMARY KEY (id, month)
        )
    """)
    return con

@app.get("/")
def home():
    return render_template_string(HTML)

@app.get("/api/records")
def get_records():
    with db() as con:
        rows = con.execute("SELECT * FROM payroll ORDER BY month DESC, name").fetchall()
    return jsonify([dict(row) for row in rows])

@app.post("/api/records")
def add_record():
    data = request.get_json(silent=True) or {}
    try:
        emp_id = str(data["id"]).strip()
        name = str(data["name"]).strip()
        month = str(data["month"]).strip()
        basic = float(data["basic"])
        allowance = float(data["allowance"])
        deduction = float(data["deduction"])
        if not emp_id or not name or not month or min(basic, allowance, deduction) < 0:
            raise ValueError
        if deduction > basic + allowance:
            return jsonify(error="Deductions cannot exceed gross salary."), 400
        net = basic + allowance - deduction
        with db() as con:
            con.execute(
                "INSERT INTO payroll VALUES (?,?,?,?,?,?,?)",
                (emp_id, name, month, basic, allowance, deduction, net)
            )
        return jsonify(success=True)
    except sqlite3.IntegrityError:
        return jsonify(error="This employee already has a record for this month."), 409
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Please enter valid employee and salary details."), 400

@app.delete("/api/records/<emp_id>/<month>")
def delete_record(emp_id, month):
    with db() as con:
        con.execute("DELETE FROM payroll WHERE id=? AND month=?", (emp_id, month))
    return jsonify(success=True)

@app.post("/api/clear")
def clear_records():
    with db() as con:
        con.execute("DELETE FROM payroll")
    return jsonify(success=True)

if __name__ == "__main__":
    db().close()
    app.run(host="0.0.0.0", port=5000, debug=False)
