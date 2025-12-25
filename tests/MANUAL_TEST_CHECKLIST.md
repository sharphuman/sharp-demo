# 🧪 Sharp Recruit - Manual Test Checklist

Use this checklist when demoing or testing the app.

---

## Pre-Demo Setup

- [ ] App is deployed and accessible
- [ ] You have a test account logged in
- [ ] Sample CV file ready (use tests/test_data/sample_cv.txt)

---

## Core Feature Tests

### 1. Authentication
- [ ] Can access the app URL
- [ ] Login page loads
- [ ] Can log in (or demo mode works)

### 2. Dashboard
- [ ] Dashboard loads without errors
- [ ] Metrics display (even if zeros)
- [ ] Navigation sidebar works

### 3. JD Writer
- [ ] Navigate to JD Writer / Content
- [ ] Enter a job title: "Senior React Developer"
- [ ] Click generate
- [ ] JD appears within 30 seconds
- [ ] Can copy/download the result

### 4. CV Screener
- [ ] Navigate to CV Screener / Screen
- [ ] Upload sample_cv.txt
- [ ] Select a pipeline/job context
- [ ] Click screen
- [ ] Score and analysis appear
- [ ] Results make sense for the CV

### 5. Pipeline View
- [ ] Navigate to Pipelines
- [ ] Create new pipeline (if empty)
- [ ] View kanban columns
- [ ] Can see candidate cards (if any)

### 6. Interview Coach
- [ ] Navigate to Interview
- [ ] Can generate interview questions
- [ ] Questions are relevant to role

---

## Quick Demo Script (5 mins)

1. **Open Dashboard** (30 sec)
   - "This is the command center - shows everything at a glance"

2. **JD Writer Demo** (1.5 min)
   - Type: "DevOps Engineer"
   - Click generate
   - "See? 30 seconds instead of an hour"

3. **CV Screener Demo** (2 min)
   - Upload sample CV
   - Show the AI score
   - "This would take 5-10 mins per CV manually"

4. **Pipeline View** (1 min)
   - Show kanban
   - "Track everyone in one place"

---

## What to Say If Something Breaks

- **Page won't load:** "Let me refresh that - we're in early access so occasional hiccups happen"
- **AI takes too long:** "The AI is thinking... usually faster but depends on complexity"
- **Error message:** "Interesting - this is exactly the feedback I need. Mind if I note this down?"

---

## After Demo Questions to Ask

1. "What did you think?"
2. "Would you use this?"
3. "What's missing?"
4. "Would you try it this week and give me feedback?"
5. "Know anyone else who might find this useful?"

---

## Test Results Log

Date: _______________
Tester: _______________

| Test | Pass/Fail | Notes |
|------|-----------|-------|
| App loads | | |
| Dashboard | | |
| JD Writer | | |
| CV Screener | | |
| Pipeline | | |
| Interview | | |

Issues found:
1. 
2. 
3. 

Overall impression:

