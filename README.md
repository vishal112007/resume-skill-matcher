# resume-skill-matcher
genai resume skill matcher
# ResumeFlix: Resume Skill Matcher

A Streamlit app that reads a CSV of resumes, finds skills with AI, and ranks resumes for a job description.

## Problem and dataset
HR teams read many resumes by hand. This app finds skills and ranks resumes fast.
Dataset: data/resumes.csv, 30 fake resumes written by me. No real personal data.

## AI workflow
1. Upload a CSV. Pandas checks the columns and computes all counts and averages.
2. Skill finder: the AI reads one resume and returns skills from a list the user types.
3. Ranking: the AI scores resumes from 0 to 100 for a job description.
4. The app removes any skill not in the list, and any resume id not in the CSV.

## Prompts
All prompts are in the prompts/ folder.

## Model
openai/gpt-oss-20b (through the Groq API)

## Test results
10 tests, all passed. See test-log.md.

## Improvement and re-test
I added one sentence to the skill prompt: "Use the exact spelling from the skill list." Tests 4, 5, 6 passed before and after, so there was no visible difference on these small tests. Details are in test-log.md.

## Responsible AI checks
- Fake data only, no real personal data.
- The API key is in .env or Streamlit Secrets, never in the code.
- AI output is checked: unknown skills and unknown resume ids are removed.
- Scores are limited to 0-100. Errors and bad AI output show clear messages.
- AI scores are a help, not a final hiring decision. A human must decide.
  
##IMAGE 
<img width="1897" height="1020" alt="Screenshot 2026-12-07 215442" src="https://github.com/user-attachments/assets/8dbf49fd-b171-436f-8435-b4612b849dc6" />

## Live app
https://resume-skill-matcher-doanwty5btfdfpxhtdtjlf.streamlit.app/

