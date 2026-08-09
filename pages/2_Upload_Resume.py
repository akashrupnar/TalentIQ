import streamlit as st
import os

from utils.database import save_candidate
from utils.resume_parser import extract_text
from utils.skill_extractor import extract_candidate_details


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Upload Resume",
    page_icon="📄",
    layout="wide"
)


# ============================================================
# FOLDER
# ============================================================

RESUME_FOLDER = "resumes"

os.makedirs(RESUME_FOLDER, exist_ok=True)


# ============================================================
# PAGE TITLE
# ============================================================

st.title("📄 Resume Upload")

st.write(
    "Upload multiple candidate resumes (PDF or DOCX) "
    "for recruitment screening."
)


# ============================================================
# UPLOAD NEW RESUMES
# ============================================================

st.subheader("📤 Upload New Resumes")

uploaded_files = st.file_uploader(
    "Upload Student Resumes",
    type=["pdf", "docx"],
    accept_multiple_files=True
)


# ============================================================
# PROCESS NEW RESUMES
# ============================================================

if uploaded_files:

    new_count = 0

    for uploaded_file in uploaded_files:

        save_path = os.path.join(
            RESUME_FOLDER,
            uploaded_file.name
        )

        # ----------------------------------------------------
        # Don't process the same file again
        # ----------------------------------------------------

        if os.path.exists(save_path):
            continue

        # ----------------------------------------------------
        # Save file permanently
        # ----------------------------------------------------

        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        new_count += 1

        # ----------------------------------------------------
        # Extract resume text
        # ----------------------------------------------------

        try:

            resume_text = extract_text(save_path)

            # ------------------------------------------------
            # Extract candidate details
            # ------------------------------------------------

            candidate = extract_candidate_details(resume_text)

            if candidate:

                # --------------------------------------------
                # Save candidate permanently in database
                # --------------------------------------------

                save_candidate(
                    candidate.get("Name", "Unknown"),
                    candidate.get("Email", ""),
                    candidate.get("Phone", ""),
                    candidate.get("Experience", ""),
                    candidate.get("Education", ""),
                    0,
                    save_path
                )

                # --------------------------------------------
                # Save current candidate in session
                # --------------------------------------------

                st.session_state["resume_text"] = resume_text
                st.session_state["candidate"] = candidate
                st.session_state["resume_path"] = save_path

                st.success(
                    f"✅ {uploaded_file.name} processed successfully!"
                )

            else:

                st.warning(
                    f"⚠️ Could not extract details from "
                    f"{uploaded_file.name}"
                )

        except Exception as e:

            st.error(
                f"❌ Error processing {uploaded_file.name}: {e}"
            )

    if new_count > 0:

        st.success(
            f"✅ {new_count} new resume(s) saved permanently!"
        )


# ============================================================
# SHOW ALL SAVED RESUMES
# ============================================================

st.divider()

st.subheader("📂 Saved Resumes")


saved_files = []

for filename in os.listdir(RESUME_FOLDER):

    if filename.lower().endswith((".pdf", ".docx")):

        saved_files.append(filename)


# Sort alphabetically
saved_files.sort()


# ============================================================
# NO RESUMES
# ============================================================

if not saved_files:

    st.info(
        "No resumes uploaded yet. "
        "Upload resumes above to get started."
    )


# ============================================================
# DISPLAY SAVED RESUMES
# ============================================================

else:

    st.success(
        f"📊 {len(saved_files)} resume(s) currently stored"
    )

    for filename in saved_files:

        file_path = os.path.join(
            RESUME_FOLDER,
            filename
        )

        with st.container(border=True):

            col1, col2, col3 = st.columns(
                [5, 2, 1]
            )

            # ------------------------------------------------
            # Resume name
            # ------------------------------------------------

            with col1:

                st.write(
                    f"### 📄 {filename}"
                )

                try:

                    resume_text = extract_text(file_path)

                    candidate = extract_candidate_details(
                        resume_text
                    )

                    if candidate:

                        name = candidate.get(
                            "Name",
                            "Unknown"
                        )

                        email = candidate.get(
                            "Email",
                            "Not Found"
                        )

                        education = candidate.get(
                            "Education",
                            "Not Found"
                        )

                        st.write(
                            f"👤 **{name}**"
                        )

                        st.write(
                            f"📧 {email}"
                        )

                        st.write(
                            f"🎓 {education}"
                        )

                except Exception as e:

                    st.warning(
                        f"Could not read resume: {e}"
                    )

            # ------------------------------------------------
            # File information
            # ------------------------------------------------

            with col2:

                file_size = os.path.getsize(
                    file_path
                ) / 1024

                st.write("📦 File Size")

                st.write(
                    f"{file_size:.2f} KB"
                )

                st.write("📌 Status")

                st.success("Saved")

            # ------------------------------------------------
            # Delete button
            # ------------------------------------------------

            with col3:

                delete_key = (
                    "delete_" +
                    filename.replace(".", "_")
                    .replace(" ", "_")
                )

                if st.button(
                    "🗑️ Delete",
                    key=delete_key
                ):

                    try:

                        os.remove(file_path)

                        st.success(
                            f"{filename} deleted."
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(
                            f"Could not delete file: {e}"
                        )