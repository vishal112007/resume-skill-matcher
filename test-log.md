\# Test Log



Model: openai/gpt-oss-20b



| # | Test | Expected | Result |

|---|------|----------|--------|

| 1 | Upload data/resumes.csv | Table and 30 resumes shown | |

| 2 | Upload an empty CSV | Error: file is empty | |

| 3 | Upload CSV with a missing column | Error: missing columns | |

| 4 | Find skills for R001 | Python, SQL, Pandas | |

| 5 | Find skills for R005 (fresher) | Only Python | |

| 6 | Skill list "COBOL, Fortran" on R001 | Warning: no skill found | |

| 7 | Find skills on a very long resume (edge case) | Works, no crash | |

| 8 | Rank with a Data Analyst job | Data analysts near the top | |

| 9 | Rank with an empty job box | Warning: paste a job description | |

| 10 | Browse search "Docker" | Only resumes with Docker | |



\## Prompt change and re-test



(We fill this later.)

