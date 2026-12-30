# RWX Blast Radius Hackathon

## Project Overview

This project was developed as part of the RWX Blast Radius Hackathon. The challenge was to build an automated test-selection and scheduling system for [SQLGlot](https://github.com/tobymao/sqlglot).

The objective was to analyse code changes, identify the tests most likely to be affected, and distribute those tests across multiple workers to reduce CI execution time while minimising the risk of missing failing tests.

Rather than running the entire test suite after every change, the solution uses information from code patches and recorded test runtimes to make targeted test-selection decisions.

## The Problem

Running a complete test suite after every code change can be time-consuming, particularly in larger projects.

The challenge involved developing a system that could:

- Analyse Git patch files to identify modified source files.
- Determine which tests were relevant to each change.
- Use recorded test execution times to estimate workloads.
- Distribute selected tests across a maximum of eight workers.
- Generate output in the required JSON Lines format.

The solution also had to operate within strict execution and resource constraints.

## My Approach

I developed a Python-based test-selection and workload-distribution system.

### 1. Change Analysis

The selector reads individual patch files and extracts the modified file paths.

It uses the affected areas of the SQLGlot codebase to determine which test categories should be considered. For example, changes to dialect implementations, parsers, generators and optimisers trigger different groups of tests.

### 2. Targeted Test Selection

The system maps identified code changes to relevant test files using predefined rules.

It also accounts for broader changes that could affect multiple areas of the codebase, selecting a wider range of tests where necessary.

### 3. Workload Distribution

Selected tests are distributed across multiple workers using a greedy load-balancing approach.

Tests are considered based on their recorded execution times, with the aim of distributing the workload as evenly as possible and reducing the time spent waiting for the slowest worker.

### 4. Output Generation

For each commit, the selector generates a JSON Lines entry containing the commit identifier and its assigned test numbers, grouped by worker.

## Technology Stack

- **Python:** Core implementation, patch analysis, test selection and scheduling.
- **Docker:** Containerisation and execution in the required environment.
- **Git and GitHub:** Version control and project management.
- **PowerShell:** Local development and testing on Windows.

## Evaluation

The solution was tested against the provided sample dataset using the hackathon's scoring script.

| Evaluation | Result |
|---|---:|
| Local sample score | 773.741 seconds |
| Missed tests in local sample | 0 |
| Official submission score | 3,100.5 seconds |

The difference between local and official evaluation highlighted the limitations of relying solely on a sample dataset. It also demonstrated the importance of evaluating test-selection strategies against unseen changes and workloads.

## Challenges and Lessons Learned

Some of the main challenges included:

- Balancing test coverage against execution time.
- Identifying relationships between source-code changes and potentially affected tests.
- Distributing workloads efficiently across multiple workers.
- Working within strict runtime and resource constraints.
- Understanding why a solution that performed well on sample data did not achieve the same results in the official evaluation.

This project strengthened my understanding of automated testing, CI optimisation, workload scheduling and the trade-offs involved in building efficient software systems.

## Future Improvements

Potential improvements include:

- Developing more precise dependency-based test selection.
- Improving the mapping between source-code changes and affected tests.
- Exploring alternative workload-scheduling algorithms.
- Improving performance against unseen code changes.
- Expanding evaluation to identify weaknesses in test-selection coverage.

## Skills Demonstrated

Python Development · Software Testing · Test Automation · CI/CD Concepts · Algorithm Design · Load Balancing · Docker · Git · Debugging · Performance Optimisation

## Project Context

Developed independently as part of the RWX Blast Radius Hackathon.

**Repository:** [RWX Blast Radius Hackathon](https://github.com/rrosieeposie/RWX--blast-radius-hackathon)
