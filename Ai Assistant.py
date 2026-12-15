import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import mysql.connector

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Hospital Assistant",
    page_icon="🏥",
    layout="wide"
)

DB_NAME = "hospital.db"


# ============================================================
# DATABASE FUNCTIONS
# ============================================================

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="24864",
        database="hospital_db"
    )


def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # Patients table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTO_INCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            email TEXT,
            created_at TEXT NOT NULL
        )
    """)

    # Appointments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTO_INCREMENT,
            patient_name TEXT NOT NULL,
            department TEXT NOT NULL,
            appointment_date TEXT NOT NULL,
            status VARCHAR(50) DEFAULT 'Pending',
            created_at TEXT NOT NULL
        )
    """)

    # Chats table
    # Chats table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTO_INCREMENT,
            question TEXT,
            response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Symptoms table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS symptom_records (
            id INTEGER PRIMARY KEY AUTO_INCREMENT,
            patient_name TEXT,
            symptoms TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()



create_tables()

# ==========================================
# DATABASE COUNTS
# ==========================================

conn = get_connection()
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM patients")
total_patients = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM appointments")
total_appointments = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM chats")
total_chats = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM symptom_records")
total_symptoms = cursor.fetchone()[0]

cursor.close()
conn.close()


# ============================================================
# HELPER FUNCTION
# ============================================================

def current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ============================================================
# HEADER
# ============================================================

st.title("🏥 AI Hospital Assistant")
st.subheader("Your Intelligent Healthcare Support System")

st.warning(
    "⚠️ This assistant provides general health information only. "
    "It does not provide a medical diagnosis or replace a qualified doctor."
)


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🏥 Navigation")

option = st.sidebar.radio(
    "Choose a module:",
    [
        "🏠 Home",
        "👤 Patient Registration",
        "🤖 AI Chatbot",
        "🩺 Symptom Checker",
        "🏥 Department Finder",
        "💊 Medicine Information",
        "📅 Appointment Assistant",
        "📊 Admin Dashboard"
    ]
)

st.sidebar.markdown("---")

st.sidebar.caption(
    "AI Hospital Assistant\nAcademic Project"
)


# ============================================================
# HOME
# ============================================================

if option == "🏠 Home":

    st.header("Welcome to AI Hospital Assistant")

    st.write("""
    This application uses Artificial Intelligence and Data Science
    techniques to provide basic healthcare assistance.
    """)

    # Database statistics

# ==========================================
# DATABASE COUNTS
# ==========================================

    conn = get_connection()
    cursor = conn.cursor()

    # Total Patients
    cursor.execute("SELECT COUNT(*) FROM patients")
    total_patients = cursor.fetchone()[0]

    # Total Appointments
    cursor.execute("SELECT COUNT(*) FROM appointments")
    total_appointments = cursor.fetchone()[0]

    # Total Chats
    cursor.execute("SELECT COUNT(*) FROM chats")
    total_chats = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "👤 Total Patients",
            total_patients
        )

    with col2:
        st.metric(
            "📅 Appointments",
            total_appointments
        )

    with col3:
        st.metric(
            "🤖 Chat Queries",
            total_chats
        )

    with col4:
        st.metric(
            "🏥 Platform",
            "Streamlit"
        )

    st.info("""
    Available services:

    • Patient Registration
    • AI Healthcare Chatbot
    • Symptom Checker
    • Hospital Department Finder
    • Medicine Information
    • Appointment Management
    • Admin Analytics
    """)


# ============================================================
# PATIENT REGISTRATION
# ============================================================

elif option == "👤 Patient Registration":

    st.header("👤 Patient Registration")

    st.write(
        "Register a patient before booking an appointment."
    )

    name = st.text_input("Patient Name")

    col1, col2 = st.columns(2)

    with col1:

        age = st.number_input(
            "Age",
            min_value=0,
            max_value=120,
            value=18
        )

    with col2:

        gender = st.selectbox(
            "Gender",
            [
                "Male",
                "Female",
                "Other"
            ]
        )

    phone = st.text_input(
        "Phone Number"
    )

    email = st.text_input(
        "Email"
    )

    if st.button("Register Patient"):

        if name.strip() == "":

            st.error(
                "Please enter patient's name."
            )

        else:

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO patients
                (name, age, gender, phone, email, created_at)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                name,
                age,
                gender,
                phone,
                email,
                current_time()
            ))

            conn.commit()
            conn.close()

            st.success(
                f"Patient {name} registered successfully!"
            )


# ============================================================
# AI CHATBOT
# ============================================================

elif option == "🤖 AI Chatbot":

    st.header("🤖 AI Hospital Chatbot")

    user_input = st.text_input(
        "Ask your healthcare-related question:",
        key="chat_input"
    )

    if st.button("Ask AI", key="ask_ai_button"):

        st.write("🔄 Button clicked!")

        if user_input.strip() == "":
            st.error("Please enter a question.")

        else:

            text = user_input.lower()

            if "appointment" in text:

                response = (
                    "I can help you prepare for an appointment. "
                    "Please select the appropriate hospital department."
                )

            elif "fever" in text:

                response = (
                    "Fever can occur for many reasons. "
                    "Monitor your symptoms and consider consulting "
                    "a healthcare professional, especially if the "
                    "fever is severe or persistent."
                )

            elif "emergency" in text or "breathing" in text:

                response = (
                    "🚨 Difficulty breathing or other emergency "
                    "symptoms can be serious. Please seek urgent "
                    "medical attention."
                )

            elif "hospital" in text:

                response = (
                    "I can provide general information about hospital "
                    "departments, appointments and healthcare services."
                )

            elif "headache" in text:

                response = (
                    "Headaches can have many possible causes. "
                    "Rest, hydration and monitoring symptoms may help, "
                    "but persistent or severe headaches should be "
                    "evaluated by a healthcare professional."
                )

            elif "cough" in text:

                response = (
                    "Cough can occur due to infections, allergies "
                    "or other causes. If it is severe, persistent, "
                    "or associated with breathing difficulty, seek "
                    "medical evaluation."
                )

            else:

                response = (
                    "I can provide general healthcare information, "
                    "but I cannot diagnose medical conditions. "
                    "For personal medical advice, please consult "
                    "a qualified healthcare professional."
                )

            st.success(response)


# ============================================================
# SYMPTOM CHECKER
# ============================================================

elif option == "🩺 Symptom Checker":

    st.header("🩺 Symptom Checker")

    st.write(
        "Select the symptoms you are experiencing."
    )

    patient_name = st.text_input(
        "Patient Name (Optional)"
    )

    symptoms = [
        "Fever",
        "Cough",
        "Headache",
        "Sore throat",
        "Stomach pain",
        "Vomiting",
        "Diarrhea",
        "Fatigue",
        "Skin rash",
        "Difficulty breathing"
    ]

    selected = st.multiselect(
        "Select symptoms:",
        symptoms
    )

    if st.button("Analyze Symptoms"):

        if not selected:

            st.warning(
                "Please select at least one symptom."
            )

        elif "Difficulty breathing" in selected:

            # Save record

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO symptom_records
                (patient_name, symptoms, created_at)
                VALUES (%s, %s, %s)
            """, (
                patient_name,
                ", ".join(selected),
                current_time()
            ))

            conn.commit()
            conn.close()

            st.error(
                "🚨 Difficulty breathing can be serious. "
                "Please seek urgent medical evaluation."
            )

        else:

            # Save record

            

            conn = None
            cursor = None

            try:
                conn = get_connection()

                if not conn.is_connected():
                    raise Exception("MySQL connection is not active")

                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO symptom_records
                    (patient_name, symptoms, created_at)
                    VALUES (%s, %s, %s)
                """, (
                    patient_name,
                    ", ".join(selected),
                    current_time()
                ))

                conn.commit()
                st.success("Symptom record saved successfully.")

            except Exception as e:
                st.error(f"Database error: {e}")

            finally:
                if cursor is not None:
                    cursor.close()

                if conn is not None and conn.is_connected():
                    conn.close()

           

# ============================================================
# DEPARTMENT FINDER
# ============================================================

elif option == "🏥 Department Finder":

    st.header("🏥 Hospital Department Finder")

    problem = st.selectbox(
        "What type of problem do you need help with?",
        [
            "General illness",
            "Heart-related concern",
            "Skin problem",
            "Bone/joint problem",
            "Eye problem",
            "Dental problem",
            "Child health",
            "Mental health",
            "Stomach/digestive problem"
        ]
    )

    departments = {

        "General illness":
            "General Medicine",

        "Heart-related concern":
            "Cardiology",

        "Skin problem":
            "Dermatology",

        "Bone/joint problem":
            "Orthopedics",

        "Eye problem":
            "Ophthalmology",

        "Dental problem":
            "Dentistry",

        "Child health":
            "Pediatrics",

        "Mental health":
            "Psychiatry / Mental Health Services",

        "Stomach/digestive problem":
            "Gastroenterology"
    }

    if st.button("Find Department"):

        st.success(
            f"Recommended department: "
            f"**{departments[problem]}**"
        )


# ============================================================
# MEDICINE INFORMATION
# ============================================================

elif option == "💊 Medicine Information":

    st.header("💊 Medicine Information")

    medicine = st.selectbox(
        "Select medicine:",
        [
            "Paracetamol",
            "Ibuprofen",
            "Cetirizine",
            "ORS"
        ]
    )

    information = {

        "Paracetamol":
            "Commonly used for temporary relief of pain "
            "and fever. Use only according to the product "
            "label or professional advice.",

        "Ibuprofen":
            "An NSAID commonly used for pain and inflammation. "
            "It may not be appropriate for everyone.",

        "Cetirizine":
            "An antihistamine commonly used for allergy symptoms.",

        "ORS":
            "Oral rehydration solution is used to help replace "
            "fluids and electrolytes during dehydration."
    }

    st.info(
        information[medicine]
    )

    st.warning(
        "Always check the medicine label and consult a "
        "pharmacist or doctor for advice specific to you."
    )


# ============================================================
# APPOINTMENT ASSISTANT
# ============================================================

elif option == "📅 Appointment Assistant":

    st.header("📅 Appointment Assistant")

    name = st.text_input(
        "Patient Name"
    )

    department = st.selectbox(
        "Select Department:",
        [
            "General Medicine",
            "Cardiology",
            "Dermatology",
            "Orthopedics",
            "Ophthalmology",
            "Pediatrics",
            "Dentistry",
            "Gastroenterology"
        ]
    )

    date = st.date_input(
        "Preferred Date"
    )

    if st.button("Book Appointment"):

        if name.strip() == "":

            st.error(
                "Please enter the patient's name."
            )

        else:

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO appointments
                (
                    patient_name,
                    department,
                    appointment_date,
                    status,
                    created_at
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                name,
                department,
                str(date),
                "Pending",
                current_time()
            ))

            conn.commit()
            cursor.close()
            conn.close()

            st.success(
                f"Appointment request created for {name} "
                f"with {department} on {date}."
            )


# ============================================================
# ADMIN DASHBOARD
# ============================================================
# ============================================================
# ADMIN DASHBOARD
# ============================================================

elif option == "📊 Admin Dashboard":

    st.header("📊 Hospital Admin Dashboard")

    # Create a NEW database connection
    conn = get_connection()

    try:

        # --------------------------------------------------------
        # KPIs
        # --------------------------------------------------------

        total_patients = cursor.execute(
            "SELECT COUNT(*) FROM patients"
        ).fetchone()[0]

        total_appointments = cursor.execute(
            "SELECT COUNT(*) FROM appointments"
        ).fetchone()[0]

        pending_appointments = cursor.execute(
            """
            SELECT COUNT(*)
            FROM appointments
            WHERE status = 'Pending'
            """
        ).fetchone()[0]

        total_chat_queries = cursor.execute(
            "SELECT COUNT(*) FROM chat_history"
        ).fetchone()[0]

        # --------------------------------------------------------
        # KPI DISPLAY
        # --------------------------------------------------------

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "👤 Patients",
                total_patients
            )

        with col2:
            st.metric(
                "📅 Appointments",
                total_appointments
            )

        with col3:
            st.metric(
                "⏳ Pending",
                pending_appointments
            )

        with col4:
            st.metric(
                "🤖 Chat Queries",
                total_chat_queries
            )

        st.markdown("---")

        # ========================================================
        # EXPORT DATA
        # ========================================================

        st.subheader("📥 Export Data")

        patients_export = pd.read_sql_query(
            "SELECT * FROM patients",
            conn
        )

        appointments_export = pd.read_sql_query(
            "SELECT * FROM appointments",
            conn
        )

        symptoms_export = pd.read_sql_query(
            "SELECT * FROM symptom_records",
            conn
        )

        chat_export = pd.read_sql_query(
            "SELECT * FROM chat_history",
            conn
        )

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                "📥 Download Patients CSV",
                patients_export.to_csv(index=False),
                "patients.csv",
                "text/csv"
            )

            st.download_button(
                "📥 Download Appointments CSV",
                appointments_export.to_csv(index=False),
                "appointments.csv",
                "text/csv"
            )

        with col2:

            st.download_button(
                "📥 Download Symptoms CSV",
                symptoms_export.to_csv(index=False),
                "symptom_records.csv",
                "text/csv"
            )

            st.download_button(
                "📥 Download Chat History CSV",
                chat_export.to_csv(index=False),
                "chat_history.csv",
                "text/csv"
            )

        st.markdown("---")

        # ========================================================
        # APPOINTMENT RECORDS
        # ========================================================

        st.subheader("📅 Appointment Records")

        appointments = pd.read_sql_query(
            """
            SELECT
                id AS ID,
                patient_name AS Patient,
                department AS Department,
                appointment_date AS Date,
                status AS Status,
                created_at AS Created
            FROM appointments
            ORDER BY id DESC
            """,
            conn
        )

        if not appointments.empty:

            st.dataframe(
                appointments,
                use_container_width=True
            )

        else:

            st.info("No appointments found.")

        # ========================================================
        # PATIENT RECORDS
        # ========================================================

        st.subheader("👤 Patient Records")

        patients = pd.read_sql_query(
            """
            SELECT
                id AS ID,
                name AS Name,
                age AS Age,
                gender AS Gender,
                phone AS Phone,
                email AS Email,
                created_at AS Registered
            FROM patients
            ORDER BY id DESC
            """,
            conn
        )

        if not patients.empty:

            st.dataframe(
                patients,
                use_container_width=True
            )

        else:

            st.info("No patients registered.")

        # ========================================================
        # DEPARTMENT ANALYSIS
        # ========================================================

        st.subheader("🏥 Department-wise Appointments")

        department_data = pd.read_sql_query(
            """
            SELECT
                department AS Department,
                COUNT(*) AS Appointments
            FROM appointments
            GROUP BY department
            ORDER BY Appointments DESC
            """,
            conn
        )

        if not department_data.empty:

            col1, col2 = st.columns(2)

            with col1:

                st.dataframe(
                    department_data,
                    use_container_width=True
                )

            with col2:

                st.bar_chart(
                    department_data.set_index("Department")
                )

        else:

            st.info("No department appointment data available.")

        # ========================================================
        # SYMPTOM RECORDS
        # ========================================================

        st.subheader("🩺 Symptom Records")

        symptoms_data = pd.read_sql_query(
            """
            SELECT
                id AS ID,
                patient_name AS Patient,
                symptoms AS Symptoms,
                created_at AS Created
            FROM symptom_records
            ORDER BY id DESC
            """,
            conn
        )

        if not symptoms_data.empty:

            st.dataframe(
                symptoms_data,
                use_container_width=True
            )

        else:

            st.info("No symptom records found.")

        # ========================================================
        # CHAT HISTORY
        # ========================================================

        st.subheader("🤖 Chatbot History")

        chat_data = pd.read_sql_query(
            """
            SELECT
                id AS ID,
                question AS Question,
                response AS Response,
                created_at AS Created
            FROM chat_history
            ORDER BY id DESC
            """,
            conn
        )

        if not chat_data.empty:

            st.dataframe(
                chat_data,
                use_container_width=True
            )

        else:

            st.info("No chatbot conversations found.")

    except Exception as e:

        st.error(f"Database error: {e}")

    finally:

        # Close connection ONLY after dashboard is completely finished
        conn.close()


# ============================================================
# FOOTER
# ============================================================

st.sidebar.markdown("---")

st.sidebar.caption(
    "🏥 AI Hospital Assistant | Academic Project"
)
