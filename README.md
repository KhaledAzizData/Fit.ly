# Fit.ly Tech: Customer Churn & Support Optimization Analysis

## 1. Data Validation & Cleaning
Before beginning the analysis, I performed a rigorous validation and cleaning process across all three datasets to ensure consistency and statistical integrity. 

### **Dataset Refinement**
* **account_info Table**
    * **Churn_status:** Transformed from ('Y'/empty string) into a boolean/integer format (1 for 'Y' & 0 for empty string) to facilitate statistical modeling and cumulative calculations. 
    * **customer_id:** Stripped the leading character (‘C’) and converted to an integer type to allow for successful merging with the support and activity tables.
    * **plan_list_price:** Verified as numerical. Conducted a distribution check which revealed a heavy right-skew, with a high volume of users at lower price points.
* **customer_support Table**
    * **user_id:** Verified to match the cleaned `customer_id`. Out of the total 401 users, 367 (91.5%) appeared in this table, indicating an unusually high support-contact rate.
    * **channel:** Discovered missing values represented by a ‘-'. These were remapped to 'Unspecified' to prevent data loss during grouping while maintaining the record of the contact method.
    * **ticket_time:** Converted to datetime objects. Utilized this to create a normalized date key for time-series analysis.
* **user_activity Table**
    * **Data Coverage:** Validation revealed a significant data gap; only 246 users (61%) had recorded activity. 
    * **Usage Gap:** Noted that 73 churned users had zero recorded activity. To avoid a "survival bias" in the activity analysis, I treated this table as a secondary segment rather than the primary driver for the whole-base churn calculation.

### **Summary of Data Validation**
* **Customer Base:** 401 unique customers; 367 (91.5%) sought customer support.
* **Churn Metrics:** 114 total churned customers (28.4% of base). 
* **Support Correlation:** 109 of the churned customers sought customer support (95.6% of the churned group). 
* **Activity Gap:** 154 users (40% of customers) had no activity records. 83 of these were churned and 71 were not.

---

## 2. Exploratory Analysis

### **A. Customer Overview**
* **Churn Distribution:** Analysis of the total customer base shows a churn rate of **28.4%**.
* **Support Engagement:** A massive majority (**91.5%**) of customers have engaged with customer support. Notably, **95.6% of all churned customers** sought support before leaving, indicating that the support experience is a critical touchpoint in the customer journey.

![Churn Pie Chart](./images/pie1.png)
![Churn Pie Chart](./images/bar1.png)
![Churn Pie Chart](./images/pie2.png)
![Churn Pie Chart](./images/bar2.png)

### **B. Impact of Support Performance**
To investigate the impact of support performance, I compared resolution times across churn statuses. 

* **Visual Evidence:** Histograms and boxplots reveal a stark contrast in wait times. Customers who stayed (Non-Churned) experienced a much tighter distribution of wait times, while churned customers faced significantly longer delays.
* **Statistical Verification:** Conducted an independent sample t-test to determine if the difference in mean resolution time was statistically significant.
    * **Mean Time (Churned):** 18.69 hours.
    * **Mean Time (Non-Churned):** 6.66 hours.
    * **P-Value:** 0.000 (T-score: 31.21).

**Conclusion:** The P-value of 0.000 confirms a statistically significant relationship between long resolution times and churn. Customers facing longer wait times are far more likely to cancel their service.

![Resolution Time Boxplot](./images/hist1.png)
![Resolution Time Boxplot](./images/hist2.png)
![Resolution Time Boxplot](./images/box.png)

### **C. Churn Velocity Over Time**
Analysis of the cumulative churn reveals a consistent upward trend.
* **Churn Velocity:** The average daily change in cumulative churn is **0.30**.
* **Impact:** This velocity translates to a loss of approximately **one customer every 3.3 days**. The steady slope suggests this is a persistent operational problem rather than a one-time event.

![Churn Line Chart](./images/line1.png)

---

## 3. Business Metrics (KPI)

### **Customer Service Delay Rate (CSDR)**
The business should monitor the percentage of support tickets that exceed a **10-hour** resolution threshold via weekly dashboards.

* **Initial Value Estimate:** Based on current data, the mean resolution time for non-churned users is 6.66 hours, while churned users are stuck at 18.69 hours (global average: 10.39 hours).
* **Target:** The initial goal is to reduce the global CSDR to **below 15%**. This target ensures that 85% of our customers receive a "retained-user experience" (resolution < 10 hours).

---

## 4. Recommendations

* **Optimize Support Staffing (High Priority):** Increase general support staffing levels to eliminate bottlenecks and ensure no customer waits longer than 10 hours.
* **Re-engagement for "Inactive" Users:** Launch an automated "Day 3" and "Day 7" email sequence for the 40% of the customer base with zero logged events. This aims to convert "Ghost Users" into active users.

---

### **Technical Stack**
* **Language:** Python 3.x
* **Libraries:** Pandas, NumPy, Matplotlib, Seaborn, SciPy (Stats)
