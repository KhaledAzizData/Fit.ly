import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# ==========================================
# 1. DATA ACQUISITION
# ==========================================
# Load the CSV files into DataFrames
user_activity = pd.read_csv('da_fitly_user_activity.csv')
account_info = pd.read_csv('da_fitly_account_info.csv')
customer_support = pd.read_csv('da_fitly_customer_support.csv')

print(f"Data Loaded Successfully:")
print(f"- User Activity: {user_activity.shape}")
print(f"- Account Info: {account_info.shape}")
print(f"- Customer Support: {customer_support.shape}\n")

# ==========================================
# 2. DATA CLEANING & PRE-PROCESSING
# ==========================================

# Check for duplicates in activity data
is_unique = not user_activity.duplicated(subset=['event_time', 'user_id']).any()
print(f"Activity uniqueness check: {'Pass' if is_unique else 'Duplicates found'}")

# Transform churn_status to boolean/integer (1 for Churn, 0 for Stayed)
account_info['churn_status'] = np.where(account_info['churn_status'] == 'Y', 1, 0).astype(int)

# Clean Support Channel column (replacing placeholders)
customer_support['channel'] = customer_support['channel'].replace('-', 'Unspecified')

# Standardize customer_id (removing 'C' prefix and converting to integer)
account_info['customer_id'] = account_info['customer_id'].str[1:].astype(int)

# ==========================================
# 3. UNIVARIATE EXPLORATORY ANALYSIS (EDA)
# ==========================================

# Visualizing Churn Distribution
plt.figure(figsize=(10, 5))
sns.countplot(data=account_info, x='churn_status', palette='coolwarm')
plt.title('Count of Churned vs. Non-Churned Customers')
plt.show()

churn_counts = account_info['churn_status'].value_counts()
plt.figure(figsize=(7, 7))
plt.pie(churn_counts, labels=['Not Churned', 'Churned'], autopct='%1.1f%%', startangle=90, colors=['skyblue', 'lightcoral'])
plt.title('Distribution of Churn Status')
plt.show()

# ==========================================
# 4. DATA INTEGRATION (MERGING)
# ==========================================

# Merge support and account info for behavior analysis
account_support_merged = pd.merge(customer_support, account_info, left_on='user_id', right_on='customer_id', how='left')

# Merge activity and account info for usage analysis
activity_info_merged = pd.merge(user_activity, account_info, left_on='user_id', right_on='customer_id', how='left')

# ==========================================
# 5. TIME-SERIES & CHURN VELOCITY
# ==========================================

temp_df = account_support_merged.copy()
temp_df['ticket_time'] = pd.to_datetime(temp_df['ticket_time'])
temp_df['ticket_date_key'] = temp_df['ticket_time'].dt.normalize()

# Generate full date range to ensure no gaps in time-series visualization
full_date_range = pd.date_range(start=temp_df['ticket_date_key'].min(), end=temp_df['ticket_date_key'].max(), freq='D')
all_days_df = pd.DataFrame({'running_date': full_date_range})

# Create cumulative churn timeline
ts_df = pd.merge(temp_df, all_days_df, left_on='ticket_date_key', right_on='running_date', how='right').sort_values('running_date')
ts_df['cumulative_churn'] = ts_df['churn_status'].cumsum()

plt.figure(figsize=(12, 6))
sns.lineplot(data=ts_df, x='running_date', y='cumulative_churn', color='teal')
plt.title('Cumulative Churn Growth Over Time')
plt.xticks(rotation=45)
plt.grid(True, linestyle='--', alpha=0.7)
plt.show()

# Calculate Slope (Average Daily Churn)
average_daily_churn_change = ts_df['cumulative_churn'].diff().mean()
print(f"Average daily change in cumulative churn: {average_daily_churn_change:.2f}\n")

# ==========================================
# 6. BIVARIATE ANALYSIS & AGGREGATION
# ==========================================

# Aggregate support metrics per user
grouped_data = account_support_merged.groupby('user_id').agg(
    mean_resolution_time_hours=('resolution_time_hours', 'mean'),
    max_churn_status=('churn_status', 'max')
).reset_index()

# Visualizing the relationship between Resolution Time and Churn
plt.figure(figsize=(10, 6))
sns.boxplot(data=grouped_data, x='max_churn_status', y='mean_resolution_time_hours', palette='viridis')
plt.title('Resolution Time Distribution by Churn Status')
plt.xlabel('Churn Status (0=Stayed, 1=Churned)')
plt.ylabel('Mean Resolution Time (Hours)')
plt.show()

# ==========================================
# 7. STATISTICAL HYPOTHESIS TESTING (T-TEST)
# ==========================================

churned_times = grouped_data[grouped_data['max_churn_status'] == 1]['mean_resolution_time_hours']
stayed_times = grouped_data[grouped_data['max_churn_status'] == 0]['mean_resolution_time_hours']

t_stat, p_val = stats.ttest_ind(churned_times, stayed_times)

print("--- STATISTICAL RESULTS ---")
print(f"Mean Time (Churned): {churned_times.mean():.2f} hours")
print(f"Mean Time (Stayed): {stayed_times.mean():.2f} hours")
print(f"T-statistic: {t_stat:.2f}")
print(f"P-value: {p_val:.4f}")

if p_val < 0.05:
    print("Result: Statistically Significant. Resolution time is a confirmed driver of churn.")
else:
    print("Result: Not Statistically Significant.")

# ==========================================
# 8. ENGAGEMENT AUDIT (ACTIVITY GAP)
# ==========================================

unique_activity_users = activity_info_merged['user_id'].nunique()
print(f"\n--- ENGAGEMENT AUDIT ---")
print(f"Users with recorded activity: {unique_activity_users} ({(unique_activity_users/401)*100:.1f}%)")
print(f"Ghost Users (Zero activity): {401 - unique_activity_users}")
