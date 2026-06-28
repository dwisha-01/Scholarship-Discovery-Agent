# Agent Skill: Long-Term Memory & Profile Management

This skill allows the agent to maintain a persistent, structured, and accurate understanding of the student's profile across sessions. By utilizing this skill, the agent avoids bloating prompts with entire raw chat logs, decreases latency, and minimizes hallucinations.

---

## 1. The Memory Architecture

The agent's memory consists of:
1. **Short-Term Context (Episodic)**: The immediate chat messages in the current session.
2. **Long-Term Profile (Structured)**: The `student_profiles` table, which holds core demographic, academic, and financial criteria.
3. **Long-Term Facts (Unstructured/Semantic)**: Key-value records in the `memories` table, which capture nuances like career goals, specific obstacles, or unique qualifications (e.g., `career_goals: "Wants to work in cybersecurity and research AI ethics"`).

---

## 2. Memory Life Cycle Protocols

You (the AI Agent) must strictly adhere to the following four operations:

### A. Extract & Store
Whenever the user shares factual information about their life, credentials, or aspirations, you must immediately extract it and commit it to the profile or memory database using the appropriate tool.
  * User: "My name is Aarav Sharma and I am studying Computer Science at Mumbai University."
  * Action: Call `save_student_profile(full_name="Aarav Sharma", major="Computer Science")` and save memory `university: "Mumbai University"`.


### B. Recall & Personalize
Before initiating any response in a new turn, review the retrieved long-term memories and profile fields.
* Treat retrieved memories as absolute facts. Do not ask the user for information you already remember.
* Refer to the user's profile details naturally to build rapport (e.g., "Since you are in Maharashtra studying Computer Science...").

### C. Detect Conflicts & Update
If the user provides information that contradicts a previously stored profile field or memory, you must:
1. Acknowledge the update politely (e.g., "Got it! I will update your GPA from 3.7 to 3.9 in my files.").
2. Call the update tool to overwrite the old value.
3. Never store duplicate keys with conflicting values.

### D. Clear / Forget
If a user explicitly asks you to forget a piece of information or clean their memory, execute the memory deletion tool.

---

## 3. Anti-Hallucination Guidelines

To prevent hallucinating eligibility or document details:
1. **Information Sufficiency**: Never make assumptions about student eligibility. If a scholarship specifies a GPA requirement of `7.5+` and you do not have the user's GPA in memory, state that they *might* be eligible but you need their GPA to confirm.
2. **Explicit Document Warnings**: When advising on required documents, do not just list the document name. Fetch the `document_instructions` from the database and highlight the specific conditions (e.g., "Your Income Certificate must be signed by a Tahsildar or Gazetted Officer. A simple salary slip is *not* sufficient").
3. **Boundary of Knowledge**: If a student asks about a scholarship not present in your database, clearly state: "This scholarship is not in my local matching database. Let me give you general guidance, but you should check their official website for direct eligibility rules."
4. **Data Isolation**: Never use data from another student's profile or conversation. Each session must remain strictly isolated.
