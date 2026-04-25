# Prompt Diary - Bank Account Reconciliation Application

## Version 1 - Initial Application Build

**AI Platform Used:** Claude.ai

**Prompt Used:**
Act as a senior Python developer and CIS 4030 tutor. I need to build a Python Bank Account Reconciliation application...

**Generated Code:**
Claude generated a complete Tkinter application with file selection, file validation, Shell Sort, master-transaction processing, duplicate check detection, bogus account detection, updated master output, and error report output.

**Assessment of Issues:**
The generated code was mostly correct. It used lists instead of dictionaries, included docstrings, used Shell Sort instead of built-in sort, and processed customer records with or without transactions. However, it did not write separate sorted customer and transaction files, even though the assignment requires sorted versions of both files as a preliminary step. The updated master output file name was also named UpdatedMaster.txt instead of UpdatedCustFile.txt.

**Refinement Needed:**
Ask Claude to revise the code so it writes SortedCustFile.txt, SortedCurTrans.txt, and UpdatedCustFile.txt while keeping the no-dictionary and no-built-in-sort requirements.
---

## Version 2 - Code Review and Fixes

**AI Platform Used:** Claude.ai

**Prompt Used:**
Review and revise the current Python script. Keep the same overall structure, but change the updated master output file name to UpdatedCustFile.txt and write sorted versions of the customer and transaction files.

**Generated Code:**
Claude revised the program to create SortedCustFile.txt, SortedCurTrans.txt, UpdatedCustFile.txt, and ErrorReport.txt. It added write_sorted_customers() and write_sorted_transactions() functions.

**Assessment of Issues:**
This version fixed the main missing requirement from Version 1. The code still uses Shell Sort, lists only, and modular functions with docstrings. The remaining improvement is that the GUI automatically saves output files in the customer file folder instead of letting the user choose an output folder.

**Refinement Needed:**
Ask Claude to add an output folder selector to the GUI and verify that the folder exists before processing.
---

## Version 3 - Final Refinement

**AI Platform Used:** Claude.ai

**Prompt Used:**
Revise the current Python script one more time. Add an output folder selector to the Tkinter GUI. Verify the output folder exists before processing. Keep all current features including no dictionaries, no built-in sort, Shell Sort, sorted output files, duplicate check detection, bogus account detection, and docstrings.

**Generated Code:**
Claude added an Output Folder field, a Browse button for selecting the folder, output folder validation, and passed the selected folder into the reconcile() function.

**Assessment of Issues:**
This version satisfies the main assignment requirements. The program now lets the user select both input files and an output folder, validates all paths, sorts both files, writes sorted files, processes transactions, creates an updated customer file, and writes errors to an error report.

**Refinement Needed:**
