import pdfplumber
import pandas as pd
import os
import matplotlib.pyplot as plt
from sentence_transformers import SentenceTransformer, util

# AI Model initialization
print("⏳ Career Graph AI initializing...")
model = SentenceTransformer('all-MiniLM-L6-v2')

def extract_text_from_pdf(pdf_path):
    if not os.path.exists(pdf_path): return "Error: File missing"
    try:
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += (page.extract_text() or "") + "\n"
        return text.strip()
    except Exception as e: return f"Error: {e}"

if __name__ == "__main__":
    # Apni file ka path yahan check karein
    resume_path = "resumes/my_resume.pdf" 
    csv_path = "jobs.csv"

    resume_text = extract_text_from_pdf(resume_path)
    jobs_df = pd.read_csv(csv_path)

    if resume_text and not resume_text.startswith("Error"):
        # AI Processing
        resume_emb = model.encode(resume_text, convert_to_tensor=True)
        scores = []
        
        for idx, row in jobs_df.iterrows():
            job_emb = model.encode(str(row['Required_Skills']), convert_to_tensor=True)
            scores.append(round(float(util.pytorch_cos_sim(resume_emb, job_emb)) * 100, 2))
        
        jobs_df['Match_Percentage'] = scores
        results = jobs_df.sort_values(by='Match_Percentage', ascending=False)

        # --- FINAL DISPLAY & ADVICE ---
        top_job = results.iloc[0]
        print(f"\n🎯 Best Match: {top_job['Job_Title']} ({top_job['Match_Percentage']}%)")
        
        # Skill Advice Logic
        req = [s.strip().lower() for s in str(top_job['Required_Skills']).split(',')]
        missing = [s for s in req if s not in resume_text.lower()]
        
        print("\n💡 AI ADVICE TO IMPROVE SCORE:")
        if missing:
            print(f"-> In skills ko resume mein add karein: {', '.join(missing).upper()}")
            print(f"-> Inhe add karne se aapka score ~20% tak badh sakta hai!")
        else:
            print("-> Aapka resume is job ke liye perfect hai!")

        # Visualization
        top_5 = results.head(5)
        plt.figure(figsize=(10, 5))
        plt.barh(top_5['Job_Title'], top_5['Match_Percentage'], color='#2a9d8f')
        plt.title('Final Career Match Analysis')
        plt.xlabel('Score (%)')
        plt.gca().invert_yaxis()
        plt.show()