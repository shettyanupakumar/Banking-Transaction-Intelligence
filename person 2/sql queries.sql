
USE Banking_Transaction_System;

-- QUERY 1: Overall Transaction Analysis
SELECT COUNT(*) AS total_transactions,
       SUM(transaction_amount) AS total_transaction_amount,
       AVG(transaction_amount) AS average_transaction_amount
FROM Transactions;


-- QUERY 2: Transaction Status Analysis
SELECT transaction_status,
       COUNT(*) AS total_transactions,
       SUM(transaction_amount) AS total_amount
FROM Transactions
GROUP BY transaction_status;


-- QUERY 3: High-Value Transaction Analysis
SELECT transaction_id, account_id, transaction_amount,
       transaction_mode, merchant_name, transaction_status
FROM Transactions
WHERE transaction_amount > 50000
ORDER BY transaction_amount DESC;

-- QUERY 4: Transaction Mode Analysis
SELECT transaction_mode,
       COUNT(*) AS total_transactions,
       SUM(transaction_amount) AS total_amount
FROM Transactions
GROUP BY transaction_mode
ORDER BY total_transactions DESC;


-- QUERY 5: Customer-Wise Transaction Analysis
SELECT a.customer_id,
       COUNT(t.transaction_id) AS total_transactions,
       SUM(t.transaction_amount) AS total_amount
FROM Accounts a
JOIN Transactions t ON a.account_id = t.account_id
GROUP BY a.customer_id
ORDER BY total_amount DESC;


-- QUERY 6: Location-Wise Transaction Analysis
SELECT transaction_location,
       COUNT(*) AS total_transactions,
       SUM(transaction_amount) AS total_amount
FROM Transactions
GROUP BY transaction_location
ORDER BY total_amount DESC;


-- QUERY 7: Repeated Transaction Analysis
SELECT account_id, merchant_name,
       COUNT(*) AS total_transactions,
       SUM(transaction_amount) AS total_amount
FROM Transactions
GROUP BY account_id, merchant_name
HAVING COUNT(*) > 1
ORDER BY total_transactions DESC;


-- QUERY 8: Transactions Within 10 Minutes
SELECT t1.account_id,
       t1.transaction_id AS transaction_1,
       t2.transaction_id AS transaction_2,
       t1.transaction_timestamp AS time_1,
       t2.transaction_timestamp AS time_2,
       t1.transaction_amount AS amount_1,
       t2.transaction_amount AS amount_2
FROM Transactions t1
JOIN Transactions t2
ON t1.account_id = t2.account_id
AND t1.transaction_id < t2.transaction_id
AND ABS(TIMESTAMPDIFF(
    MINUTE,
    t1.transaction_timestamp,
    t2.transaction_timestamp
)) <= 10
ORDER BY t1.account_id, t1.transaction_timestamp;


-- QUERY 9: Account-Wise Transaction Status
SELECT account_id, transaction_status,
       COUNT(*) AS total_transactions,
       SUM(transaction_amount) AS total_amount
FROM Transactions
GROUP BY account_id, transaction_status
ORDER BY account_id, transaction_status;


-- QUERY 10: Credit and Debit Analysis
SELECT transaction_type,
       COUNT(*) AS total_transactions,
       SUM(transaction_amount) AS total_amount,
       AVG(transaction_amount) AS average_amount
FROM Transactions
GROUP BY transaction_type;


-- QUERY 11: Merchant-Wise Transaction Analysis
SELECT merchant_name,
       COUNT(*) AS total_transactions,
       SUM(transaction_amount) AS total_amount
FROM Transactions
GROUP BY merchant_name
ORDER BY total_amount DESC;


-- QUERY 12: Date-Wise Transaction Analysis
SELECT DATE(transaction_timestamp) AS transaction_date,
       COUNT(*) AS total_transactions,
       SUM(transaction_amount) AS total_amount
FROM Transactions
GROUP BY DATE(transaction_timestamp)
ORDER BY transaction_date;


-- QUERY 13: Monthly Transaction Analysis
SELECT DATE_FORMAT(transaction_timestamp, '%Y-%m') AS transaction_month,
       COUNT(*) AS total_transactions,
       SUM(transaction_amount) AS total_amount
FROM Transactions
GROUP BY DATE_FORMAT(transaction_timestamp, '%Y-%m')
ORDER BY transaction_month;


-- QUERY 14: Unusual High-Value Transaction Analysis
SELECT transaction_id, account_id,
       transaction_timestamp, transaction_amount,
       transaction_mode, merchant_name, transaction_status
FROM Transactions
WHERE transaction_amount >= 50000
ORDER BY transaction_amount DESC;

USE Banking_Transaction_System;

SELECT
    COUNT(*) AS total_transactions,
    SUM(transaction_amount) AS total_amount,
    AVG(transaction_amount) AS average_amount,
    MIN(transaction_amount) AS minimum_amount,
    MAX(transaction_amount) AS maximum_amount
FROM Transactions;
