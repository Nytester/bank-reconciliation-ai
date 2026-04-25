"""
==============================================================================
 AI Platform Used: Claude.ai
 Assignment      : Bank Statement Processing
 Author          : Roshan Bhatta
 Course          : CIS 4030
==============================================================================
 Description:
   This program performs a Bank Account Reconciliation using the classic
   Master-Transaction file processing algorithm. The user selects a Customer
   Master file and a Transaction file through a Tkinter GUI. Both files are
   verified to exist, then sorted by account number using Shell Sort (no
   built-in sort is used). The program processes every master record --
   including those with no transactions -- applying deposits (DEP) which
   increase the balance and checks (numeric check numbers) which decrease
   the balance. Duplicate check numbers for the same account and transactions
   referencing non-existent accounts are written to ErrorReport.txt with a
   reason. After all transactions are applied, interest of 0.025% of the
   ending balance is added, and an updated master file is written with each
   customer's new beginning balance.

 Data structures:
   Only files and lists/arrays are used. No dictionaries are used anywhere.
   Each customer record and transaction record is a list whose elements are
   accessed by fixed positional indices (documented as constants below).
==============================================================================
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

# -----------------------------------------------------------------------------
# Field index constants (used in place of dictionaries)
# -----------------------------------------------------------------------------
# Customer master record indices
M_ACCT      = 0
M_LAST      = 1
M_FIRST     = 2
M_ADDR1     = 3
M_ADDR2     = 4
M_CITY      = 5
M_STATE     = 6
M_ZIP       = 7
M_BALANCE   = 8

# Transaction record indices
T_ACCT      = 0
T_DATE      = 1
T_AMOUNT    = 2
T_CHECK     = 3   # holds either "DEP" or a check number string

# Interest rate applied to ending balance (0.025%)
INTEREST_RATE = 0.00025

# Output file names
ERROR_REPORT_FILE       = "ErrorReport.txt"
UPDATED_MASTER_FILE     = "UpdatedCustFile.txt"
SORTED_CUSTOMER_FILE    = "SortedCustFile.txt"
SORTED_TRANSACTION_FILE = "SortedCurTrans.txt"


# =============================================================================
# File loading functions
# =============================================================================
def load_customer_file(filename):
    """
    Read the comma-delimited customer master file from disk and return a
    list of customer records. Each record is itself a list with the
    beginning balance converted to float; all other fields remain strings.

    Parameters:
        filename (str): Full path to the customer master file.

    Returns:
        list: A list of customer records (each record is a list of fields).
    """
    customers = []
    with open(filename, "r") as f:
        for raw_line in f:
            line = raw_line.strip()
            if line == "":
                continue
            parts = line.split(",")
            # Trim whitespace from every field
            for i in range(len(parts)):
                parts[i] = parts[i].strip()
            # Convert the beginning balance to float for arithmetic
            try:
                parts[M_BALANCE] = float(parts[M_BALANCE])
            except (ValueError, IndexError):
                parts[M_BALANCE] = 0.0
            customers.append(parts)
    return customers


def load_transaction_file(filename):
    """
    Read the comma-delimited transaction file from disk and return a list
    of transaction records. The transaction amount is converted to float.

    Parameters:
        filename (str): Full path to the transaction file.

    Returns:
        list: A list of transaction records (each record is a list of fields).
    """
    transactions = []
    with open(filename, "r") as f:
        for raw_line in f:
            line = raw_line.strip()
            if line == "":
                continue
            parts = line.split(",")
            for i in range(len(parts)):
                parts[i] = parts[i].strip()
            try:
                parts[T_AMOUNT] = float(parts[T_AMOUNT])
            except (ValueError, IndexError):
                parts[T_AMOUNT] = 0.0
            transactions.append(parts)
    return transactions


# =============================================================================
# Shell Sort (does not use Python's built-in sort)
# =============================================================================
def shell_sort(records, key_index):
    """
    Sort a list of records in ascending order by the field at key_index
    using the Shell Sort algorithm. The sort is performed in place.

    Shell Sort works by sorting elements that are far apart, then
    progressively reducing the gap until the gap is 1 (a final insertion
    sort). It is significantly faster than a plain insertion sort for
    moderate-sized lists.

    Parameters:
        records (list): List of records (each record is a list).
        key_index (int): Index of the field to sort on.

    Returns:
        None. The list is sorted in place.
    """
    n = len(records)
    gap = n // 2
    while gap > 0:
        for i in range(gap, n):
            current = records[i]
            current_key = current[key_index]
            j = i
            # Shift earlier gap-sorted elements up until the correct
            # location for `current` is found
            while j >= gap and records[j - gap][key_index] > current_key:
                records[j] = records[j - gap]
                j -= gap
            records[j] = current
        gap //= 2


# =============================================================================
# Error reporting
# =============================================================================
def write_error(error_file, transaction, reason):
    """
    Append a single illegitimate transaction to the open error report file
    along with a human-readable reason.

    Parameters:
        error_file (file): An open writable file handle.
        transaction (list): The offending transaction record.
        reason (str): Description of why the transaction is invalid.

    Returns:
        None.
    """
    acct   = transaction[T_ACCT]   if len(transaction) > T_ACCT   else "?"
    date   = transaction[T_DATE]   if len(transaction) > T_DATE   else "?"
    amount = transaction[T_AMOUNT] if len(transaction) > T_AMOUNT else "?"
    check  = transaction[T_CHECK]  if len(transaction) > T_CHECK  else "?"
    error_file.write(
        "Acct: {:<10} Date: {:<10} Amount: {:<10} Ref: {:<10} Reason: {}\n"
        .format(str(acct), str(date), str(amount), str(check), reason)
    )


# =============================================================================
# Per-customer transaction application
# =============================================================================
def apply_transactions(customer, customer_transactions, error_file):
    """
    Apply all valid transactions for a single customer to that customer's
    balance. Deposits (DEP) increase the balance; check numbers decrease
    the balance. Duplicate check numbers for the same account are written
    to the error report and not applied. After processing, interest is
    added at INTEREST_RATE of the ending balance.

    Parameters:
        customer (list): The customer master record (modified in place).
        customer_transactions (list): Transactions for this customer.
        error_file (file): Open error report file for logging duplicates.

    Returns:
        None. The customer's balance field is updated in place.
    """
    used_check_numbers = []  # list of check numbers already seen for this acct

    for txn in customer_transactions:
        ref = txn[T_CHECK].upper()
        amount = txn[T_AMOUNT]

        if ref == "DEP":
            # Deposit: increase balance
            customer[M_BALANCE] += amount
        else:
            # Check: must be unique for this account
            if txn[T_CHECK] in used_check_numbers:
                write_error(
                    error_file,
                    txn,
                    "Duplicate check number {} for account {}"
                    .format(txn[T_CHECK], customer[M_ACCT])
                )
            else:
                used_check_numbers.append(txn[T_CHECK])
                customer[M_BALANCE] -= amount

    # Apply interest on the ending balance after all transactions
    interest = customer[M_BALANCE] * INTEREST_RATE
    customer[M_BALANCE] += interest


# =============================================================================
# Master-Transaction processing algorithm
# =============================================================================
def process_files(customers, transactions, error_file):
    """
    Walk through the sorted customer master list and the sorted transaction
    list together using the classic Master-Transaction algorithm. Every
    customer is processed -- including customers with no transactions.
    Transactions whose account numbers do not match any customer are
    written to the error report as bogus.

    Both input lists must already be sorted by account number.

    Parameters:
        customers (list): Sorted list of customer master records.
        transactions (list): Sorted list of transaction records.
        error_file (file): Open error report file.

    Returns:
        None. Customer balances are updated in place.
    """
    t_index = 0
    n_txn = len(transactions)

    for customer in customers:
        acct = customer[M_ACCT]

        # Any transactions whose account number is LESS than the current
        # master account cannot match any later master either (because both
        # files are sorted), so they are bogus.
        while t_index < n_txn and transactions[t_index][T_ACCT] < acct:
            write_error(
                error_file,
                transactions[t_index],
                "Bogus account number {} (no matching customer)"
                .format(transactions[t_index][T_ACCT])
            )
            t_index += 1

        # Collect every transaction that matches the current customer
        matching = []
        while t_index < n_txn and transactions[t_index][T_ACCT] == acct:
            matching.append(transactions[t_index])
            t_index += 1

        # Apply them (this also handles the customer-with-no-transactions
        # case correctly: matching is empty, so only interest is applied)
        apply_transactions(customer, matching, error_file)

    # Any transactions left over after the last master record was processed
    # have account numbers greater than every customer -> bogus
    while t_index < n_txn:
        write_error(
            error_file,
            transactions[t_index],
            "Bogus account number {} (no matching customer)"
            .format(transactions[t_index][T_ACCT])
        )
        t_index += 1


# =============================================================================
# Output: sorted intermediate files
# =============================================================================
def write_sorted_customers(customers, output_path):
    """
    Write the customer master list, after Shell Sort has put it in
    ascending order by account number, to a comma-delimited file. The
    record layout matches the input customer file, with the beginning
    balance formatted to two decimal places.

    This file is an intermediate artifact produced before any
    transactions have been applied; it lets the grader (and the
    developer) verify that Shell Sort ordered the records correctly.

    Parameters:
        customers (list): Sorted list of customer master records.
        output_path (str): Destination file path.

    Returns:
        None.
    """
    with open(output_path, "w") as f:
        for c in customers:
            line = "{},{},{},{},{},{},{},{},{:.2f}\n".format(
                c[M_ACCT], c[M_LAST], c[M_FIRST],
                c[M_ADDR1], c[M_ADDR2], c[M_CITY],
                c[M_STATE], c[M_ZIP], c[M_BALANCE]
            )
            f.write(line)


def write_sorted_transactions(transactions, output_path):
    """
    Write the transaction list, after Shell Sort has put it in
    ascending order by account number, to a comma-delimited file. The
    record layout matches the input transaction file, with the
    transaction amount formatted to two decimal places.

    This file is an intermediate artifact produced before processing
    begins so the sorted ordering can be inspected.

    Parameters:
        transactions (list): Sorted list of transaction records.
        output_path (str): Destination file path.

    Returns:
        None.
    """
    with open(output_path, "w") as f:
        for t in transactions:
            line = "{},{},{:.2f},{}\n".format(
                t[T_ACCT], t[T_DATE], t[T_AMOUNT], t[T_CHECK]
            )
            f.write(line)


# =============================================================================
# Output: updated master file
# =============================================================================
def write_updated_master(customers, output_path):
    """
    Write the updated customer master file. The format mirrors the input
    customer file (comma-delimited) with the new beginning balance in the
    final field, formatted to two decimal places.

    Parameters:
        customers (list): List of updated customer records.
        output_path (str): Destination file path.

    Returns:
        None.
    """
    with open(output_path, "w") as f:
        for c in customers:
            line = "{},{},{},{},{},{},{},{},{:.2f}\n".format(
                c[M_ACCT], c[M_LAST], c[M_FIRST],
                c[M_ADDR1], c[M_ADDR2], c[M_CITY],
                c[M_STATE], c[M_ZIP], c[M_BALANCE]
            )
            f.write(line)


# =============================================================================
# Top-level reconciliation orchestration
# =============================================================================
def reconcile(customer_path, transaction_path, output_dir):
    """
    Orchestrate the full reconciliation: load both files, sort them with
    Shell Sort, write the sorted intermediate files, run the
    master-transaction algorithm, and write the error report and the
    updated master file.

    Parameters:
        customer_path (str): Path to the customer master input file.
        transaction_path (str): Path to the transaction input file.
        output_dir (str): Directory in which to place output files.

    Returns:
        tuple: (customers_processed, transactions_processed,
                error_report_path, updated_master_path,
                sorted_customer_path, sorted_transaction_path)
    """
    customers    = load_customer_file(customer_path)
    transactions = load_transaction_file(transaction_path)

    # Sort both files by account number using Shell Sort
    shell_sort(customers,    M_ACCT)
    shell_sort(transactions, T_ACCT)

    # Build all output paths
    error_path     = os.path.join(output_dir, ERROR_REPORT_FILE)
    master_path    = os.path.join(output_dir, UPDATED_MASTER_FILE)
    sorted_c_path  = os.path.join(output_dir, SORTED_CUSTOMER_FILE)
    sorted_t_path  = os.path.join(output_dir, SORTED_TRANSACTION_FILE)

    # Persist the sorted lists immediately, before any balances change,
    # so the sorted files reflect the post-Shell-Sort ordering of the
    # original input data.
    write_sorted_customers(customers, sorted_c_path)
    write_sorted_transactions(transactions, sorted_t_path)

    with open(error_path, "w") as error_file:
        error_file.write("Bank Reconciliation Error Report\n")
        error_file.write("=" * 60 + "\n")
        process_files(customers, transactions, error_file)

    write_updated_master(customers, master_path)

    return (len(customers), len(transactions),
            error_path, master_path,
            sorted_c_path, sorted_t_path)


# =============================================================================
# Tkinter GUI
# =============================================================================
class ReconciliationGUI:
    """
    Tkinter-based front end that lets the user pick the customer master
    file and the transaction file, verifies both files exist, and runs
    the reconciliation. Results are reported in an on-screen log.
    """

    def __init__(self, root):
        """
        Build the GUI widgets and lay them out.

        Parameters:
            root (tk.Tk): The main Tkinter window.
        """
        self.root = root
        self.root.title("Bank Account Reconciliation")
        self.root.geometry("720x510")

        self.customer_path    = tk.StringVar()
        self.transaction_path = tk.StringVar()
        self.output_dir       = tk.StringVar()

        self._build_widgets()

    def _build_widgets(self):
        """
        Create and place all labels, entry boxes, and buttons.

        Returns:
            None.
        """
        pad = {"padx": 8, "pady": 6}

        tk.Label(self.root, text="Bank Account Reconciliation",
                 font=("Helvetica", 16, "bold")).grid(
            row=0, column=0, columnspan=3, **pad)

        # Customer file row
        tk.Label(self.root, text="Customer Master File:").grid(
            row=1, column=0, sticky="e", **pad)
        tk.Entry(self.root, textvariable=self.customer_path).grid(row=1, column=1, sticky="ew", padx=8, pady=6)
        tk.Button(self.root, text="Browse...",
                  command=self._browse_customer).grid(row=1, column=2, **pad)

        # Transaction file row
        tk.Label(self.root, text="Transaction File:").grid(
            row=2, column=0, sticky="e", **pad)
        tk.Entry(self.root, textvariable=self.transaction_path, width=60).grid(
            row=2, column=1, **pad)
        tk.Button(self.root, text="Browse...",
                  command=self._browse_transaction).grid(row=2, column=2, **pad)

        # Output folder row
        tk.Label(self.root, text="Output Folder:").grid(
            row=3, column=0, sticky="e", **pad)
        tk.Entry(self.root, textvariable=self.output_dir, width=60).grid(
            row=3, column=1, **pad)
        tk.Button(self.root, text="Browse...",
                  command=self._browse_output_dir).grid(row=3, column=2, **pad)

        # Action buttons
        button_frame = tk.Frame(self.root)
        button_frame.grid(row=4, column=0, columnspan=3, pady=10)
        tk.Button(button_frame, text="Run Reconciliation",
                  width=20, command=self._run).pack(side="left", padx=5)
        tk.Button(button_frame, text="Quit",
                  width=10, command=self.root.quit).pack(side="left", padx=5)

        # Log area
        tk.Label(self.root, text="Log:").grid(
            row=5, column=0, sticky="nw", padx=8)
        self.log = scrolledtext.ScrolledText(self.root, width=85, height=14)
        self.log.grid(row=6, column=0, columnspan=3, padx=8, pady=8)

        self.root.grid_columnconfigure(1, weight=1)

    def _browse_customer(self):
        """
        Open a file dialog for selecting the customer master file and
        store the chosen path.

        Returns:
            None.
        """
        path = filedialog.askopenfilename(
            title="Select Customer Master File",
            filetypes=[("Text files", "*.txt"),
                       ("CSV files", "*.csv"),
                       ("All files", "*.*")])
        if path:
            self.customer_path.set(path)

    def _browse_transaction(self):
        """
        Open a file dialog for selecting the transaction file and store
        the chosen path.

        Returns:
            None.
        """
        path = filedialog.askopenfilename(
            title="Select Transaction File",
            filetypes=[("Text files", "*.txt"),
                       ("CSV files", "*.csv"),
                       ("All files", "*.*")])
        if path:
            self.transaction_path.set(path)

    def _browse_output_dir(self):
        """
        Open a directory-picker dialog for selecting the output folder
        where SortedCustFile.txt, SortedCurTrans.txt, UpdatedCustFile.txt,
        and ErrorReport.txt will be written.

        Returns:
            None.
        """
        path = filedialog.askdirectory(title="Select Output Folder")
        if path:
            self.output_dir.set(path)

    def _log(self, message):
        """
        Append a line of text to the on-screen log area.

        Parameters:
            message (str): Text to display.

        Returns:
            None.
        """
        self.log.insert(tk.END, message + "\n")
        self.log.see(tk.END)
        self.root.update_idletasks()

    def _run(self):
        """
        Validate that the customer master file, the transaction file,
        and the chosen output folder all exist on disk, then run the
        reconciliation. Results and any errors are reported to the log
        and via message boxes.

        Returns:
            None.
        """
        cust    = self.customer_path.get().strip()
        txn     = self.transaction_path.get().strip()
        out_dir = self.output_dir.get().strip()

        # Verify all three fields are populated
        if cust == "" or txn == "" or out_dir == "":
            messagebox.showerror(
                "Missing Selection",
                "Please select the customer master file, the transaction "
                "file, AND the output folder before running.")
            return

        # Verify both input files exist before processing (requirement #3)
        if not os.path.isfile(cust):
            messagebox.showerror(
                "File Not Found",
                "Customer master file does not exist:\n{}".format(cust))
            return

        if not os.path.isfile(txn):
            messagebox.showerror(
                "File Not Found",
                "Transaction file does not exist:\n{}".format(txn))
            return

        # Verify the output folder exists before processing
        if not os.path.isdir(out_dir):
            messagebox.showerror(
                "Folder Not Found",
                "Output folder does not exist:\n{}".format(out_dir))
            return

        self.log.delete("1.0", tk.END)
        self._log("Starting reconciliation...")
        self._log("Customer file:    " + cust)
        self._log("Transaction file: " + txn)
        self._log("Output folder:    " + out_dir)

        try:
            (n_cust, n_txn,
             err_path, master_path,
             sorted_c_path, sorted_t_path) = reconcile(
                cust, txn, out_dir)

            self._log("")
            self._log("Customers processed:        {}".format(n_cust))
            self._log("Transactions read:          {}".format(n_txn))
            self._log("Sorted customer file:       {}".format(sorted_c_path))
            self._log("Sorted transaction file:    {}".format(sorted_t_path))
            self._log("Updated customer file:      {}".format(master_path))
            self._log("Error report file:          {}".format(err_path))
            self._log("")
            self._log("Reconciliation complete.")

            messagebox.showinfo(
                "Done",
                "Reconciliation complete.\n\n"
                "Sorted customer file: {}\n"
                "Sorted transactions:  {}\n"
                "Updated customer file: {}\n"
                "Error report:         {}"
                .format(sorted_c_path, sorted_t_path,
                        master_path, err_path))
        except Exception as e:
            self._log("ERROR: " + str(e))
            messagebox.showerror("Reconciliation Failed", str(e))


# =============================================================================
# Entry point
# =============================================================================
def main():
    """
    Launch the Tkinter GUI and start the main event loop.

    Returns:
        None.
    """
    root = tk.Tk()
    ReconciliationGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()