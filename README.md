# Smart LRC Study Pod & Discussion Room Allocator

A Python-based project designed to improve study pod and group discussion room allocation in a university library.

## About the Project

During busy academic periods, students may reserve study spaces but fail to arrive. This can leave valuable study spaces unused.

Our project addresses this problem through a simple Python-based reservation system.

## Features

- Study pod and group discussion room reservations
- Student ID validation
- Prevention of duplicate bookings
- 20-minute check-in rule
- Automatic release of unused reservations (Ghost Sweep)
- Alternative pod suggestions when a selected zone is full
- Dashboard showing zone utilization
- CSV-based data storage
- Activity logging
- Automated test cases

## Technologies Used

- Python 3
- CSV
- VS Code

## Project Structure

```text
smart-lrc-study-pod-allocator/
├── main.py
├── pods.csv
├── sample_data.csv
├── test_cases.py
├── test_results.txt
├── README.md
├── requirements.txt
└── docs/
```

## How to Run

1. Clone or download this repository.
2. Open the project folder in VS Code.
3. Open the terminal.
4. Run:

```bash
python main.py
```

## Run Tests

Execute:

```bash
python test_cases.py
```

**Testing result: 42 passed, 0 failed.**

## Team Members

- Ashmit Pandey – Team Leader
- Parikshit
- Rupesh
- Swarnim Tiwari

## Important Note

This project uses simulated pod data, sample student IDs and a simulated clock. It is an academic prototype and is not connected to the actual Bennett University LRC reservation system.

## Future Improvements

- Real-time clock integration
- Automatic background reservation release
- Student ID verification
- Graphical user interface
- Database integration

## Academic Project

Computational Thinking and Programming (2026CSAE100)

Bennett University | Academic Year 2026–27
