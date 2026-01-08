import requests
import base64
from typing import Dict, List, Optional
from datetime import datetime
import json


class SimpleFINClient:
    """
    Client for interacting with SimpleFIN Bridge API
    
    Setup instructions:
    1. Download SimpleFIN Bridge from https://bridge.simplefin.org/
    2. Install and run the Bridge application
    3. Connect your TD account through the Bridge UI
    4. Get your Setup Token from the Bridge
    5. Use claim_access_url() to convert setup token to access URL (one-time)
    6. Save the access URL for future use
    """
    
    def __init__(self, access_url: Optional[str] = None):
        """
        Initialize SimpleFIN client
        
        Args:
            access_url: Your SimpleFIN access URL (after claiming setup token)
                       Format: https://username:password@bridge.simplefin.org/simplefin
        """
        self.access_url = access_url
        self.username = None
        self.password = None
        self.base_url = None
        
        if access_url:
            self._parse_access_url(access_url)
    
    def _parse_access_url(self, access_url: str):
        """Parse the access URL to extract credentials and base URL"""
        scheme, rest = access_url.split('//', 1)
        auth, rest = rest.split('@', 1)
        self.username, self.password = auth.split(':', 1)
        self.base_url = scheme + '//' + rest
        self.access_url = access_url
    
    @staticmethod
    def claim_access_url(setup_token: str) -> str:
        """
        Claim an access URL from a setup token (one-time operation)
        
        Args:
            setup_token: Base64-encoded setup token from SimpleFIN Bridge
        
        Returns:
            Access URL to use for future requests
        """
        # Decode the setup token to get claim URL
        claim_url = base64.b64decode(setup_token).decode('utf-8')
        
        # POST to claim URL to get access URL
        response = requests.post(claim_url)
        response.raise_for_status()
        
        access_url = response.text.strip()
        print(f"Access URL claimed successfully!")
        print(f"Save this URL securely for future use:")
        print(f"{access_url}\n")
        
        return access_url
    
    def _make_request(self, endpoint: str = '') -> Dict:
        """Make authenticated request to SimpleFIN API"""
        if not self.access_url:
            raise ValueError("Access URL not set. Initialize with access_url or claim one first.")
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = requests.get(
                url,
                auth=(self.username, self.password),
                headers={'Accept': 'application/json'}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error making request: {e}")
            raise
    
    def get_accounts(self) -> Dict:
        """
        Get all accounts with transactions
        
        Returns:
            Dict containing accounts array with transactions
        """
        return self._make_request('/accounts')
    
    def get_transactions(self, 
                        start_date: Optional[str] = None, 
                        end_date: Optional[str] = None) -> List[Dict]:
        """
        Get transactions for all accounts
        
        Args:
            start_date: Start date in YYYY-MM-DD format (optional)
            end_date: End date in YYYY-MM-DD format (optional)
        
        Returns:
            List of transaction dictionaries with account info
        """
        endpoint = '/accounts'
        
        # Add date parameters if provided
        params = []
        if start_date:
            params.append(f"start-date={start_date}")
        if end_date:
            params.append(f"end-date={end_date}")
        
        if params:
            endpoint += '?' + '&'.join(params)
        
        data = self._make_request(endpoint)
        
        # Extract all transactions from all accounts
        all_transactions = []
        if 'accounts' in data:
            for account in data['accounts']:
                if 'transactions' in account:
                    for txn in account['transactions']:
                        # Add account context to each transaction
                        txn['account_id'] = account.get('id')
                        txn['account_name'] = account.get('name')
                        txn['account_balance'] = account.get('balance')
                        all_transactions.append(txn)
        
        return all_transactions
    
    def print_accounts(self):
        """Print accounts in SimpleFIN's format (similar to their example)"""
        data = self.get_accounts()
        
        if 'accounts' not in data:
            print("No accounts found")
            return
        
        for account in data['accounts']:
            # Convert balance-date timestamp to datetime
            balance_date = datetime.fromtimestamp(account['balance-date'])
            # Balance is already in dollars as a string
            balance = float(account['balance'])
            
            print(f"\n{balance_date} {balance:>8.2f} {account['name']}")
            print('-' * 60)
            
            if 'transactions' in account:
                for txn in account['transactions']:
                    posted = datetime.fromtimestamp(txn['posted'])
                    # Amount is already in dollars as a string
                    amount = float(txn['amount'])
                    print(f"{posted} {amount:>8.2f} {txn['description']}")
    
    def export_to_csv(self, 
                     transactions_file: str = 'transactions.csv',
                     balances_file: str = 'balances.csv'):
        """
        Export transactions and balances to CSV files
        
        Args:
            transactions_file: Path to transactions CSV file
            balances_file: Path to balances CSV file
        """
        import csv
        
        # Export transactions
        transactions = self.get_transactions()
        
        if transactions:
            fieldnames = [
                'posted_date', 'description', 'amount', 'account_name', 
                'account_id', 'transaction_id', 'memo'
            ]
            
            with open(transactions_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
                writer.writeheader()
                
                for txn in transactions:
                    txn['posted_date'] = datetime.fromtimestamp(
                        txn['posted']
                    ).strftime('%Y-%m-%d %H:%M:%S')
                    txn['amount'] = float(txn['amount'])
                    txn['transaction_id'] = txn.get('id', '')
                    writer.writerow(txn)
            
            print(f"Exported {len(transactions)} transactions to {transactions_file}")
        else:
            print("No transactions found")
        
        # Export balances
        summaries = self.get_account_summary()
        
        if summaries:
            balance_fieldnames = [
                'account_name', 'account_id', 'balance', 'available_balance',
                'balance_date', 'currency', 'transaction_count'
            ]
            
            with open(balances_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=balance_fieldnames)
                writer.writeheader()
                
                for summary in summaries:
                    summary['account_name'] = summary.pop('name')
                    summary['account_id'] = summary.pop('id')
                    summary['balance_date'] = summary['balance_date'].strftime('%Y-%m-%d %H:%M:%S')
                    writer.writerow(summary)
            
            print(f"Exported {len(summaries)} account balances to {balances_file}")
        else:
            print("No account balances found")
    
    def get_account_summary(self) -> List[Dict]:
        """Get summary of all accounts with balances"""
        data = self.get_accounts()
        
        summaries = []
        if 'accounts' in data:
            for account in data['accounts']:
                summary = {
                    'name': account.get('name'),
                    'id': account.get('id'),
                    'balance': float(account.get('balance', 0)),
                    'available_balance': float(account.get('available-balance', 0)),
                    'balance_date': datetime.fromtimestamp(account['balance-date']),
                    'currency': account.get('currency', 'USD'),
                    'transaction_count': len(account.get('transactions', []))
                }
                summaries.append(summary)
        
        return summaries
    
    def export_account_stats(self, stats_file: str = 'account_stats.txt'):
        """
        Export detailed account statistics to a text file
        
        Args:
            stats_file: Path to output text file
        """
        data = self.get_accounts()
        
        if 'accounts' not in data or not data['accounts']:
            print("No accounts found")
            return
        
        with open(stats_file, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("ACCOUNT STATISTICS REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 70 + "\n\n")
            
            total_balance = 0
            total_transactions = 0
            
            for account in data['accounts']:
                name = account.get('name', 'Unknown')
                account_id = account.get('id', 'N/A')
                balance = float(account.get('balance', 0))
                available = float(account.get('available-balance', 0))
                balance_date = datetime.fromtimestamp(account['balance-date'])
                currency = account.get('currency', 'USD')
                transactions = account.get('transactions', [])
                
                total_balance += balance
                total_transactions += len(transactions)
                
                # Write account header
                f.write(f"Account: {name}\n")
                f.write("-" * 70 + "\n")
                f.write(f"  Account ID: {account_id}\n")
                f.write(f"  Currency: {currency}\n")
                f.write(f"  Balance: ${balance:,.2f}\n")
                f.write(f"  Available Balance: ${available:,.2f}\n")
                f.write(f"  Balance Date: {balance_date.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"  Total Transactions: {len(transactions)}\n")
                
                if transactions:
                    # Calculate transaction statistics
                    amounts = [float(txn['amount']) for txn in transactions]
                    debits = [amt for amt in amounts if amt < 0]
                    credits = [amt for amt in amounts if amt > 0]
                    
                    f.write(f"\n  Transaction Summary:\n")
                    f.write(f"    Total Debits: {len(debits)} transactions, ${sum(debits):,.2f}\n")
                    f.write(f"    Total Credits: {len(credits)} transactions, ${sum(credits):,.2f}\n")
                    f.write(f"    Largest Debit: ${min(debits):,.2f}\n" if debits else "    Largest Debit: $0.00\n")
                    f.write(f"    Largest Credit: ${max(credits):,.2f}\n" if credits else "    Largest Credit: $0.00\n")
                    f.write(f"    Average Transaction: ${sum(amounts) / len(amounts):,.2f}\n")
                    
                    # Get date range
                    timestamps = [txn['posted'] for txn in transactions]
                    earliest = datetime.fromtimestamp(min(timestamps))
                    latest = datetime.fromtimestamp(max(timestamps))
                    f.write(f"    Date Range: {earliest.strftime('%Y-%m-%d')} to {latest.strftime('%Y-%m-%d')}\n")
                
                f.write("\n" + "=" * 70 + "\n\n")
            
            # Write overall summary
            f.write("OVERALL SUMMARY\n")
            f.write("-" * 70 + "\n")
            f.write(f"Total Accounts: {len(data['accounts'])}\n")
            f.write(f"Total Balance: ${total_balance:,.2f}\n")
            f.write(f"Total Transactions: {total_transactions}\n")
            f.write("\n" + "=" * 70 + "\n")
        
        print(f"Exported account statistics to {stats_file}")


# Example usage functions
def setup_new_connection():
    """One-time setup to claim access URL from setup token"""
    print("SimpleFIN Bridge - New Connection Setup")
    print("=" * 60)
    print("Get your Setup Token from SimpleFIN Bridge application\n")
    
    setup_token = input('Paste your Setup Token: ').strip()
    
    # Claim the access URL
    access_url = SimpleFINClient.claim_access_url(setup_token)
    
    # Save it to a file for future use
    with open('simplefin_access.txt', 'w') as f:
        f.write(access_url)
    
    print("Access URL saved to simplefin_access.txt")
    print("Keep this file secure - it contains your credentials!")
    
    return access_url


def load_access_url():
    """Load saved access URL from file"""
    try:
        with open('simplefin_access.txt', 'r') as f:
            return f.read().strip()
    except FileNotFoundError:
        print("No saved access URL found. Run setup_new_connection() first.")
        return None


if __name__ == "__main__":
    print("SimpleFIN Bridge Python Client")
    print("=" * 60)
    print("\nUsage:")
    print("1. First time: Run setup_new_connection() to claim your access URL")
    print("2. After setup: Load access URL and fetch data\n")
    
    # Example: First time setup (uncomment when ready)
    # access_url = setup_new_connection()
    
    # Example: Regular usage (uncomment after setup)
    access_url = load_access_url()
    
    if access_url:
        client = SimpleFINClient(access_url)
        
        # Print all accounts with transactions
        client.print_accounts()
        
        # Export to CSV files
        client.export_to_csv('td_transactions.csv', 'td_balances.csv')
        
        # Export account statistics to text file
        client.export_account_stats('td_account_stats.txt')
        
        # Get account summaries
        summaries = client.get_account_summary()
        print("\nAccount Summary:")
        for summary in summaries:
            print(f"\n{summary['name']}")
            print(f"  Balance: ${summary['balance']:.2f}")
            print(f"  Transactions: {summary['transaction_count']}")