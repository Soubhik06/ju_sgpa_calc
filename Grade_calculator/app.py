import streamlit as st
import pandas as pd

GRADE_OPTIONS = ["S (10)", "A (9)", "B (8)", "C (7)", "D (6)", "E (5)", "X (0)"]
GRADE_MAP: dict[str, tuple[str, int]] = {
    "S (10)": ("S", 10),
    "A (9)":  ("A", 9),
    "B (8)":  ("B", 8),
    "C (7)":  ("C", 7),
    "D (6)":  ("D", 6),
    "E (5)":  ("E", 5),
    "X (0)":  ("X", 0),
}


def calculate_marks(ct_marks: float, semester_marks: float) -> float:
    """Return total marks used for grading."""
    return ct_marks + 0.7 * semester_marks


def get_grade(total_marks: float, is_humanities: bool) -> tuple[str, int]:
    """Return (grade_letter, grade_point) based on the grading scheme."""
    if is_humanities:
        if total_marks >= 70:
            return "S", 10
        elif total_marks >= 65:
            return "A", 9
        elif total_marks >= 60:
            return "B", 8
        elif total_marks >= 55:
            return "C", 7
        elif total_marks >= 50:
            return "D", 6
        elif total_marks >= 40:
            return "E", 5
        else:
            return "X", 0
    else:
        if total_marks >= 90:
            return "S", 10
        elif total_marks >= 80:
            return "A", 9
        elif total_marks >= 70:
            return "B", 8
        elif total_marks >= 60:
            return "C", 7
        elif total_marks >= 50:
            return "D", 6
        elif total_marks >= 40:
            return "E", 5
        else:
            return "X", 0


def compute_sgpa(credits: list[float], grade_points: list[int]) -> float:
    """Return SGPA = Σ(ci * gi) / Σ(ci)."""
    total_credits = sum(credits)
    if total_credits == 0:
        return 0.0
    weighted = sum(c * g for c, g in zip(credits, grade_points))
    return round(weighted / total_credits, 2)

st.set_page_config(page_title="JU SGPA Calculator", layout="wide")
st.title("JU SGPA Calculator")
st.markdown("---")

top_col1, top_col2 = st.columns(2)
num_theory = top_col1.selectbox(
    "Number of THEORY subjects",
    options=list(range(0, 13)),
    index=5,
)
num_labs = top_col2.selectbox(
    "Number of LAB subjects",
    options=list(range(0, 13)),
    index=1,
)
theory_names: list[str] = []
theory_credits: list[float] = []
theory_ct: list[float] = []
theory_sem: list[float] = []
theory_hum: list[bool] = []
if num_theory > 0:
    st.markdown("###  Theory Subjects")
    for i in range(num_theory):
        with st.container():
            cols = st.columns([3, 1.2, 1.5, 1.5, 1.2])
            default_name = f"Subject {i + 1}"
            name = cols[0].text_input("Subject Name", value=default_name, key=f"th_name_{i}")
            credit = cols[1].number_input("Credits", min_value=0.0, step=0.5, value=3.0, key=f"th_credit_{i}")
            ct = cols[2].number_input("CT Avg (out of 30)", min_value=0.0, max_value=30.0, step=0.5, value=0.0, key=f"th_ct_{i}")
            sem = cols[3].number_input("Sem Marks (out of 100)", min_value=0.0, max_value=100.0, step=0.5, value=0.0, key=f"th_sem_{i}")

            is_default_name = name.strip().lower() == default_name.lower()
            auto_humanities = "sociology" in name.strip().lower() or "humanities" in name.strip().lower()

            if auto_humanities:
                is_hum = True
                cols[4].markdown("<br>", unsafe_allow_html=True)
                cols[4].info("Humanities ✓")
            elif is_default_name:
                cols[4].markdown("<br>", unsafe_allow_html=True)
                is_hum = cols[4].checkbox("Soc?", key=f"th_hum_{i}")
            else:
                is_hum = False
                cols[4].markdown("<br><br>", unsafe_allow_html=True)

            theory_names.append(name)
            theory_credits.append(credit)
            theory_ct.append(ct)
            theory_sem.append(sem)
            theory_hum.append(is_hum)

lab_names: list[str] = []
lab_credits: list[float] = []
lab_grades: list[str] = []

if num_labs > 0:
    st.markdown("###  Lab Subjects")
    for j in range(num_labs):
        with st.container():
            cols = st.columns([3, 1.5, 2])
            default_lab = f"Lab {j + 1}"
            lname = cols[0].text_input("Lab Name", value=default_lab, key=f"lab_name_{j}")
            lcredit = cols[1].number_input("Credits", min_value=0.0, step=0.5, value=2.0, key=f"lab_credit_{j}")
            lgrade = cols[2].selectbox("Expected Grade", options=GRADE_OPTIONS, index=0, key=f"lab_grade_{j}")

            lab_names.append(lname)
            lab_credits.append(lcredit)
            lab_grades.append(lgrade)

st.markdown("---")

if st.button("📊 Calculate SGPA", type="primary", use_container_width=True):
    
    errors: list[str] = []

    for i in range(num_theory):
        if not theory_names[i].strip():
            errors.append(f"Theory subject {i + 1}: name cannot be empty.")
        if theory_ct[i] > 30:
            errors.append(f"{theory_names[i]}: CT marks ({theory_ct[i]}) exceed 30.")
        if theory_sem[i] > 100:
            errors.append(f"{theory_names[i]}: Semester marks ({theory_sem[i]}) exceed 100.")
        if theory_credits[i] <= 0:
            errors.append(f"{theory_names[i]}: Credits must be > 0.")

    for j in range(num_labs):
        if not lab_names[j].strip():
            errors.append(f"Lab {j + 1}: name cannot be empty.")
        if lab_credits[j] <= 0:
            errors.append(f"{lab_names[j]}: Credits must be > 0.")

    if num_theory == 0 and num_labs == 0:
        errors.append("Add at least one subject or lab.")

    if errors:
        for e in errors:
            st.error(e)
    else:
        rows = []
        all_credits: list[float] = []
        all_gp: list[int] = []

        # Theory rows
        for i in range(num_theory):
            final = calculate_marks(theory_ct[i], theory_sem[i])
            grade, gp = get_grade(final, theory_hum[i])
            all_credits.append(theory_credits[i])
            all_gp.append(gp)
            rows.append(
                {
                    "Subject Name": theory_names[i],
                    "Credits": theory_credits[i],
                    "CT Marks": theory_ct[i],
                    "Semester Marks": theory_sem[i],
                    "Final Marks Used": round(final, 2),
                    "Grade": grade,
                    "Grade Points": gp,
                }
            )

        # Lab rows
        for j in range(num_labs):
            grade_letter, gp = GRADE_MAP[lab_grades[j]]
            all_credits.append(lab_credits[j])
            all_gp.append(gp)
            rows.append(
                {
                    "Subject Name": lab_names[j],
                    "Credits": lab_credits[j],
                    "CT Marks": "-",
                    "Semester Marks": "-",
                    "Final Marks Used": "-",
                    "Grade": grade_letter,
                    "Grade Points": gp,
                }
            )

        ## kono fail ache ki na
        has_fail = any(gp == 0 for gp in all_gp)
        adjusted_gp = [5 if gp == 0 else gp for gp in all_gp]
        for idx, row in enumerate(rows):
            row["Adjusted Grade Points"] = adjusted_gp[idx]

        df = pd.DataFrame(rows)

        st.markdown("### 📝 Marksheet")
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("---")

        if has_fail:
            st.markdown(
                "<h2 style='text-align:center; color:#E53935;'>"
                "SGPA Status: X (Fail in Semester)</h2>",
                unsafe_allow_html=True,
            )
            estimated_sgpa = compute_sgpa(all_credits, adjusted_gp)
            st.markdown(
                f"<h3 style='text-align:center; color:#FF9800;'>"
                f"Estimated SGPA (if X were replaced by E): {estimated_sgpa}</h3>",
                unsafe_allow_html=True,
            )
        else:
            sgpa = compute_sgpa(all_credits, all_gp)
            st.markdown(
                f"<h2 style='text-align:center; color:#4CAF50;'>SGPA: {sgpa}</h2>",
                unsafe_allow_html=True,
            )

        
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Marksheet as CSV",
            data=csv,
            file_name="marksheet.csv",
            mime="text/csv",
            use_container_width=True,
        )
