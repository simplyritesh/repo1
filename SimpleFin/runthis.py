from simplefin_client import SimpleFINClient, load_access_url

access_url = load_access_url()
client = SimpleFINClient(access_url)

# Export all three files at once
client.export_to_csv('transactions.csv', 'balances.csv')
client.export_account_stats('account_stats.txt')