import json
from app.db.database import engine, Base, SessionLocal
from app.db.models import Scholarship

def seed_database():
    # Create tables
    Base.metadata.create_all(bind=engine)
    print("Database tables created.")

    db = SessionLocal()
    try:
        # Clear existing scholarships first to ensure we only have our clean Indian INR list
        db.query(Scholarship).delete()
        db.commit()


        mock_scholarships = [
            Scholarship(
                name="Rajarshi Chhatrapati Shahu Maharaj Shikshan Shulk Shishyavrutti Yojna (EBC)",
                description="Provides 50% tuition and exam fee waiver to economically backward class (EBC) students studying in professional and non-professional courses in Maharashtra.",
                provider="Directorate of Higher Education, Maharashtra",
                type="Government",
                amount="50% Tuition & Exam Fee Waiver",
                deadline="2026-03-31",
                min_gpa=5.0,
                max_income=800000.0,
                eligible_states="Maharashtra,MH",
                eligible_majors="All",
                eligible_categories="General,Open,EBC",
                required_documents="Domicile Certificate,Income Certificate,Marksheet,College Admission Letter,Cap Round Allotment Letter",
                document_instructions={
                    "Domicile Certificate": "Must be issued by Maharashtra State authority proving state residency.",
                    "Income Certificate": "Annual household income certificate issued by Tahsildar for financial year 2025-26 showing income below ₹8 Lakhs.",
                    "Marksheet": "Attested marksheet of previous qualifying examination.",
                    "College Admission Letter": "Proof of active enrollment in a college recognized by the Maharashtra State Board/University.",
                    "Cap Round Allotment Letter": "Required for professional courses to prove admission through the centralized allotment process."
                }
            ),
            Scholarship(
                name="MahaDBT Post-Matric Scholarship Scheme for SC Students",
                description="100% tuition and examination fee waiver for students belonging to Scheduled Caste (SC) category in Maharashtra to pursue higher education.",
                provider="Social Justice and Special Assistance, Maharashtra",
                type="Government",
                amount="100% Tuition & Exam Fee Waiver + Allowance",
                deadline="2026-03-31",
                min_gpa=5.0,
                max_income=250000.0,
                eligible_states="Maharashtra,MH",
                eligible_majors="All",
                eligible_categories="SC",
                required_documents="Caste Certificate,Income Certificate,Marksheet,Domicile Certificate",
                document_instructions={
                    "Caste Certificate": "Official caste certificate issued by competent authority in Maharashtra.",
                    "Income Certificate": "Tahsildar-issued certificate demonstrating annual income below ₹2.5 Lakhs.",
                    "Marksheet": "Marksheet of the previous academic year.",
                    "Domicile Certificate": "Residency proof for Maharashtra."
                }
            ),
            Scholarship(
                name="MahaDBT Post-Matric Scholarship to OBC Students",
                description="Fee concession and scholarship for Other Backward Classes (OBC) students pursuing undergraduate degrees in Maharashtra.",
                provider="VJNT, OBC and SBC Welfare Department, Maharashtra",
                type="Government",
                amount="50% Tuition Fee Waiver",
                deadline="2026-03-31",
                min_gpa=5.0,
                max_income=800000.0,
                eligible_states="Maharashtra,MH",
                eligible_majors="All",
                eligible_categories="OBC",
                required_documents="Caste Certificate,Caste Validity Certificate,Income Certificate,Marksheet,Domicile Certificate",
                document_instructions={
                    "Caste Certificate": "OBC Caste Certificate issued by Maharashtra State.",
                    "Caste Validity Certificate": "Official Caste Validity Certificate issued by Scrutiny Committee.",
                    "Income Certificate": "Tahsildar certificate showing family income below ₹8 Lakhs.",
                    "Marksheet": "Copy of previous qualifying exam marksheet.",
                    "Domicile Certificate": "Residency proof for Maharashtra state."
                }
            ),
            Scholarship(
                name="MahaDBT Post-Matric Scholarship Scheme for ST Students",
                description="Government scholarship providing 100% fee coverage and allowances for Scheduled Tribe (ST) students in Maharashtra.",
                provider="Tribal Development Department, Maharashtra",
                type="Government",
                amount="100% Tuition Fee Waiver + Maintenance Allowance",
                deadline="2026-03-31",
                min_gpa=5.0,
                max_income=250000.0,
                eligible_states="Maharashtra,MH",
                eligible_majors="All",
                eligible_categories="ST",
                required_documents="Caste Certificate,Income Certificate,Marksheet,Domicile Certificate",
                document_instructions={
                    "Caste Certificate": "ST Caste Certificate issued by competent authority.",
                    "Income Certificate": "Annual income certificate below ₹2.5 Lakhs.",
                    "Marksheet": "Passing marksheet of last exam.",
                    "Domicile Certificate": "Residency certificate for Maharashtra state."
                }
            ),
            Scholarship(
                name="NSP Central Sector Scheme of Scholarship for College and University Students",
                description="Financial support for meritorious students from non-wealthy families to meet a part of their day-to-day expenses while pursuing higher studies.",
                provider="Department of Higher Education, India",
                type="Government",
                amount="₹12,000 per year",
                deadline="2026-01-15",
                min_gpa=8.0,
                max_income=450000.0,
                eligible_states="All",
                eligible_majors="All",
                eligible_categories="General,OBC,SC,ST,Minority",
                required_documents="Income Certificate,Marksheet,Domicile Certificate,Resume",
                document_instructions={
                    "Income Certificate": "Family income proof issued by authorized revenue officer below ₹4.5 Lakhs.",
                    "Marksheet": "Class 12th board marksheet showing above 80th percentile (equivalent to ~8.0 CGPA).",
                    "Domicile Certificate": "State Domicile / residency certificate.",
                    "Resume": "Brief CV containing candidate profile details."
                }
            ),
            Scholarship(
                name="NSP Pragati Scholarship Scheme for Girl Students (Technical Degree)",
                description="An AICTE initiative providing scholarship support to girls pursuing technical education (Engineering/IT) to advance women empowerment.",
                provider="All India Council for Technical Education (AICTE)",
                type="Government",
                amount="₹50,000 per year",
                deadline="2026-02-15",
                min_gpa=6.0,
                max_income=800000.0,
                eligible_states="All",
                eligible_majors="Computer Science,Information Technology,Mechanical Engineering,Electrical Engineering,Electronics,Civil Engineering",
                eligible_categories="All",
                required_documents="College Admission Letter,Income Certificate,Marksheet,Letter of Recommendation",
                document_instructions={
                    "College Admission Letter": "Proof of admission to first year degree course in an AICTE approved institution.",
                    "Income Certificate": "Annual family income certificate below ₹8 Lakhs.",
                    "Marksheet": "Qualifying exam marksheet copy.",
                    "Letter of Recommendation": "Recommendation signed by the Head of Institution."
                }
            ),
            Scholarship(
                name="NSP Post Matric Scholarship for Minorities",
                description="Encourages students from minority communities to pursue higher education by reducing financial burdens.",
                provider="Ministry of Minority Affairs, India",
                type="Government",
                amount="₹6,000 to ₹12,000 per year",
                deadline="2026-01-15",
                min_gpa=5.0,
                max_income=200000.0,
                eligible_states="All",
                eligible_majors="All",
                eligible_categories="Minority",
                required_documents="Minority Community Certificate,Income Certificate,Marksheet,Domicile Certificate",
                document_instructions={
                    "Minority Community Certificate": "Self-declaration of community verified by local religious head/institution.",
                    "Income Certificate": "Annual income proof below ₹2 Lakhs.",
                    "Marksheet": "Previous class marksheet showing 50% or above marks.",
                    "Domicile Certificate": "State residency certificate."
                }
            ),
            Scholarship(
                name="Karnataka SSP Post-Matric Scholarship for SC/ST",
                description="Karnataka state fee waiver and education grant for students belonging to Scheduled Caste and Scheduled Tribe categories.",
                provider="Social Welfare Department, Karnataka",
                type="Government",
                amount="100% Tuition Fee & Hostel Reimbursement",
                deadline="2026-02-28",
                min_gpa=5.0,
                max_income=250000.0,
                eligible_states="Karnataka,KA",
                eligible_majors="All",
                eligible_categories="SC,ST",
                required_documents="Caste Certificate,Income Certificate,College Admission Letter,State Domicile Certificate",
                document_instructions={
                    "Caste Certificate": "Caste certificate issued by RD-One / Karnataka revenue department.",
                    "Income Certificate": "Tahsildar income certificate showing below ₹2.5 Lakhs.",
                    "College Admission Letter": "Verification of admission details from college portal.",
                    "State Domicile Certificate": "Domicile proving residency in Karnataka."
                }
            ),
            Scholarship(
                name="UP Post-Matric Scholarship for OBC & General",
                description="Uttar Pradesh state scholarship for OBC and General category students studying in intermediate and higher education colleges.",
                provider="Social Welfare Department, Uttar Pradesh",
                type="Government",
                amount="Fee Reimbursement up to ₹30,000",
                deadline="2026-01-31",
                min_gpa=5.5,
                max_income=200000.0,
                eligible_states="Uttar Pradesh,UP",
                eligible_majors="All",
                eligible_categories="General,OBC",
                required_documents="Income Certificate,Marksheet,Domicile Certificate,Caste Certificate",
                document_instructions={
                    "Income Certificate": "Family annual income below ₹2 Lakhs for UP candidates.",
                    "Marksheet": "Marksheet of previous class examination.",
                    "Domicile Certificate": "Residency proof in Uttar Pradesh.",
                    "Caste Certificate": "Caste certificate (required for OBC candidates)."
                }
            ),
            Scholarship(
                name="HDFC Bank Parivartan's ECS Scholarship",
                description="A private scholarship designed to support meritorious students from disadvantaged families in completing their degrees.",
                provider="HDFC Bank CSR Program",
                type="Private",
                amount="₹30,000 to ₹75,000 per year",
                deadline="2026-09-30",
                min_gpa=6.0,
                max_income=250000.0,
                eligible_states="All",
                eligible_majors="All",
                eligible_categories="All",
                required_documents="Marksheet,Income Certificate,College Fee Receipt,Resume",
                document_instructions={
                    "Marksheet": "Marksheet of the previous qualifying examination showing 60%+ marks.",
                    "Income Certificate": "Annual household income certificate demonstrating income below ₹2.5 Lakhs.",
                    "College Fee Receipt": "Current academic year admission fee receipt.",
                    "Resume": "Standard resume outlining qualifications."
                }
            ),
            Scholarship(
                name="Tata Trusts Professional Education Scholarship",
                description="Private scholarship assisting students pursuing graduate or postgraduate professional degrees (like engineering or medicine) in India.",
                provider="Tata Trusts Foundation",
                type="Private",
                amount="Up to ₹50,000 professional grant",
                deadline="2026-10-31",
                min_gpa=6.5,
                max_income=400000.0,
                eligible_states="All",
                eligible_majors="All",
                eligible_categories="All",
                required_documents="Marksheet,Income Certificate,College Fee Receipt,Letter of Recommendation",
                document_instructions={
                    "Marksheet": "Previous year marksheet showing 65%+ marks.",
                    "Income Certificate": "Income certificate showing total family earnings below ₹4 Lakhs.",
                    "College Fee Receipt": "Official fee structure and current receipt from the college.",
                    "Letter of Recommendation": "Recommendation letter from department faculty."
                }
            ),
            Scholarship(
                name="Reliance Foundation Undergraduate Scholarship",
                description="Supports highly promising undergraduate students across India with merit-cum-means assistance to fulfill their educational goals.",
                provider="Reliance Foundation",
                type="Private",
                amount="Up to ₹2,00,000 per year",
                deadline="2026-10-15",
                min_gpa=6.0,
                max_income=1500000.0,
                eligible_states="All",
                eligible_majors="All",
                eligible_categories="All",
                required_documents="Marksheet,Income Tax Returns,College Fee Receipt,Statement of Purpose",
                document_instructions={
                    "Marksheet": "Class 12th board marksheet showing 60% or above marks.",
                    "Income Tax Returns": "Annual family income certificate or latest ITR copy showing income below ₹15 Lakhs.",
                    "College Fee Receipt": "Proof of active enrollment in college.",
                    "Statement of Purpose": "Essay describing career achievements and objectives."
                }
            ),
            Scholarship(
                name="Aditya Birla Capital Scholarship Scheme",
                description="Provides financial assistance to meritorious students from low-income families to continue their higher secondary or undergraduate studies.",
                provider="Aditya Birla Capital Foundation",
                type="Private",
                amount="Up to ₹60,000",
                deadline="2026-11-30",
                min_gpa=6.0,
                max_income=600000.0,
                eligible_states="All",
                eligible_majors="All",
                eligible_categories="All",
                required_documents="Marksheet,Income Certificate,College Fee Receipt",
                document_instructions={
                    "Marksheet": "Previous class marksheet showing 60% or above marks.",
                    "Income Certificate": "Annual household income certificate showing income below ₹6 Lakhs.",
                    "College Fee Receipt": "Proof of active college enrollment and fee payment."
                }
            ),
            Scholarship(
                name="Kotak Kanya Scholarship",
                description="Supports meritorious girl students from underprivileged backgrounds to pursue professional graduation/undergraduate courses from recognized institutes in India.",
                provider="Kotak Education Foundation",
                type="Private",
                amount="Up to ₹1.5 Lakhs per year",
                deadline="2026-10-31",
                min_gpa=7.5,
                max_income=600000.0,
                eligible_states="All",
                eligible_majors="All",
                eligible_categories="All",
                required_documents="Marksheet,Income Certificate,College Admission Letter,College Fee Receipt",
                document_instructions={
                    "Marksheet": "Class 12th board marksheet showing 75% or above marks.",
                    "Income Certificate": "Annual household income certificate demonstrating income below ₹6 Lakhs.",
                    "College Admission Letter": "Proof of admission to a professional graduation course.",
                    "College Fee Receipt": "Current academic year fee payment receipt."
                }
            ),
            Scholarship(
                name="L'Oréal India For Young Women In Science Scholarship",
                description="Supports young women to pursue graduation degrees in any scientific field (Pure Sciences, Applied Sciences, Engineering, Medicine, etc.) in India.",
                provider="L'Oréal India",
                type="Private",
                amount="Up to ₹2,50,000",
                deadline="2026-10-15",
                min_gpa=8.5,
                max_income=600000.0,
                eligible_states="All",
                eligible_majors="Computer Science,Information Technology,Mechanical Engineering,Electrical Engineering,Electronics,Civil Engineering,Science",
                eligible_categories="All",
                required_documents="Marksheet,Income Certificate,College Admission Letter",
                document_instructions={
                    "Marksheet": "Class 12th board marksheet showing 85% or above in PCB/PCM.",
                    "Income Certificate": "Annual household income certificate demonstrating income below ₹6 Lakhs.",
                    "College Admission Letter": "Proof of admission to a science undergraduate program."
                }
            )
        ]

        db.bulk_save_objects(mock_scholarships)
        db.commit()
        print(f"Successfully seeded {len(mock_scholarships)} scholarships.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
