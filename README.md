# Smart LRC Study Pod & Discussion Room Allocator

Python project for Computational Thinking and Programming (2026CSAE100), Bennett University.
Team: Ashmit Pandey, Parikshit, Rupesh, Swarnim Tiwari.

A simple terminal program for LRC study pods and GD rooms. Students reserve a pod, check in within
20 minutes, and a "ghost sweep" frees reservations that were not used. If a zone is full, the program
suggests a free pod in another wing or floor. A dashboard shows how much each zone is used.

**All data is sample / simulated. Time is a simulated clock in minutes.**

## How to run
1. Install Python 3 (nothing else is needed).
2. Open a terminal in the `Python_Code` folder.
3. `python main.py`
4. Tests: `python test_cases.py`

## Menu
| No. | Action | No. | Action |
|-----|--------|-----|--------|
| 1 | View all pods | 6 | Cancel a reservation |
| 2 | Dashboard | 7 | Ghost sweep |
| 3 | Reserve a pod | 8 | Move the clock |
| 4 | Check in | 9 | Load sample data |
| 5 | Check out | 0 | Save and exit |

Demo order: 9, 2, 3 (single pod, zone 2, ID S26CSEU3041, purpose 1, yes), 4 (GL-3, same ID), 8 (5), 7, 2, 5 (GL-3, same ID), 0.

## Folders
- `Python_Code`: main.py, pods.csv, sample_data.csv, test_cases.py, test_results.txt
- `Report`: Final_Report.docx (and PDF)
- `Presentation`: Final_Presentation.pptx (speaker notes inside)
- `Viva`: Viva_Questions.docx
- `Screenshots`: terminal captures of real runs
- `Diagrams`: flowcharts, trees, charts used in the report

## Rules
- Pod states: AVAILABLE, RESERVED, OCCUPIED
- Check-in allowed up to and including 20 minutes after booking
- GD room needs 3 to 6 students; one active booking per student
