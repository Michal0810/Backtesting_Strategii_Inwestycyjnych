import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings('ignore')


class VectorizedBacktester:

    def __init__(self, symbol, start_date, end_date, fast_window, slow_window, ma_type='SMA', commission=0.0039):
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.fast_window = fast_window
        self.slow_window = slow_window
        self.ma_type = ma_type
        self.commission = commission
        self.data = None
        self.results = {}

    def fetch_data(self):
        print(f"Pobieranie danych dla: {self.symbol}...")
        ticker = f"{self.symbol}.WA"
        df = yf.download(ticker, start=self.start_date, end=self.end_date, progress=False)

        if df.empty:
            raise ValueError("Brak danych! Sprawdź ticker lub daty.")

        try:
            price_series = df['Adj Close']
        except KeyError:
            price_series = df['Close']

        self.data = pd.DataFrame(price_series.squeeze().rename('Price'))

        self.data.ffill(inplace=True)

    def generate_signals(self):
        if self.ma_type == 'SMA':
            self.data['Fast_MA'] = self.data['Price'].rolling(window=self.fast_window).mean()
            self.data['Slow_MA'] = self.data['Price'].rolling(window=self.slow_window).mean()
        elif self.ma_type == 'EMA':
            self.data['Fast_MA'] = self.data['Price'].ewm(span=self.fast_window, adjust=False).mean()
            self.data['Slow_MA'] = self.data['Price'].ewm(span=self.slow_window, adjust=False).mean()

        self.data['Signal'] = np.where(self.data['Fast_MA'] > self.data['Slow_MA'], 1, 0)

        self.data['Position'] = self.data['Signal'].shift(1)

    def run_backtest(self):

        self.data['Market_Returns'] = self.data['Price'].pct_change()

        self.data['Strategy_Returns'] = self.data['Position'] * self.data['Market_Returns']

        self.data['Trades'] = self.data['Position'].diff().abs()

        self.data['Strategy_Returns'] = np.where(
            self.data['Trades'] == 1,
            self.data['Strategy_Returns'] - self.commission,
            self.data['Strategy_Returns']
        )

        self.data.dropna(inplace=True)

        self.data['Equity_BuyHold'] = (1 + self.data['Market_Returns']).cumprod()
        self.data['Equity_Strategy'] = (1 + self.data['Strategy_Returns']).cumprod()

        self._calculate_metrics()

    def _calculate_metrics(self):
        days = len(self.data)
        years = days / 252.0

        cagr_bh = (self.data['Equity_BuyHold'].iloc[-1]) ** (1 / years) - 1
        cagr_strat = (self.data['Equity_Strategy'].iloc[-1]) ** (1 / years) - 1

        sharpe_bh = (self.data['Market_Returns'].mean() / self.data['Market_Returns'].std()) * np.sqrt(252)
        sharpe_strat = (self.data['Strategy_Returns'].mean() / self.data['Strategy_Returns'].std()) * np.sqrt(252)

        cummax_bh = self.data['Equity_BuyHold'].cummax()
        drawdown_bh = (self.data['Equity_BuyHold'] - cummax_bh) / cummax_bh
        mdd_bh = drawdown_bh.min()

        cummax_strat = self.data['Equity_Strategy'].cummax()
        drawdown_strat = (self.data['Equity_Strategy'] - cummax_strat) / cummax_strat
        mdd_strat = drawdown_strat.min()

        self.results = {
            'CAGR_BnH': round(cagr_bh * 100, 2),
            'CAGR_Strategy': round(cagr_strat * 100, 2),
            'Sharpe_BnH': round(sharpe_bh, 2),
            'Sharpe_Strategy': round(sharpe_strat, 2),
            'MDD_BnH': round(mdd_bh * 100, 2),
            'MDD_Strategy': round(mdd_strat * 100, 2),
            'Total_Trades': int(self.data['Trades'].sum())
        }

    def print_results(self):
        print("-" * 50)
        print(f"WYNIKI BACKTESTU: {self.symbol} | {self.ma_type} ({self.fast_window}/{self.slow_window})")
        print(f"Koszty transakcyjne: {self.commission * 100}%")
        print("-" * 50)
        print(f"Liczba transakcji:   {self.results['Total_Trades']}")
        print(f"CAGR Buy & Hold:     {self.results['CAGR_BnH']}%")
        print(f"CAGR Strategia:      {self.results['CAGR_Strategy']}%")
        print(f"Sharpe Buy & Hold:   {self.results['Sharpe_BnH']}")
        print(f"Sharpe Strategia:    {self.results['Sharpe_Strategy']}")
        print(f"Max Drawdown BnH:    {self.results['MDD_BnH']}%")
        print(f"Max Drawdown Strat:  {self.results['MDD_Strategy']}%")
        print("-" * 50)

    def plot_equity(self):
        plt.figure(figsize=(12, 6))
        plt.plot(self.data.index, self.data['Equity_BuyHold'], label='Buy & Hold', color='gray', alpha=0.7)
        plt.plot(self.data.index, self.data['Equity_Strategy'], label=f'Strategia {self.ma_type}', color='blue')
        plt.title(f"Krzywa Kapitału: {self.symbol} | {self.ma_type} {self.fast_window}/{self.slow_window}")
        plt.xlabel("Data")
        plt.ylabel("Wartość portfela (Start = 1.0)")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()


if __name__ == "__main__":

    START = "2010-01-01"
    END = "2023-12-31"

    print("=" * 60)
    print(" WITAJ W SYMULATORZE BACKTESTINGU WIG20")
    print("=" * 60)
    print("Dostępne symbole to m.in.: PKO, PEO, PZU, KGH, PKN, CDR, DNP, ALE, LPP, KTY")
    print("Wpisz 'EXIT' aby zakończyć działanie programu.")
    print("=" * 60)

    while True:
        wybor_spolki = input("\n[?] Podaj symbol spółki z WIG20 (lub EXIT): ").strip().upper()

        if wybor_spolki == 'EXIT':
            print("\nZamykanie symulatora. Dziękuję za testy!")
            break
        elif wybor_spolki == "":
            print("Symbol nie może być pusty. Spróbuj ponownie.")
            continue

        try:
            print(f"\n---> Inicjalizacja środowiska testowego dla: {wybor_spolki} <---")

            tester_ema = VectorizedBacktester(
                symbol=wybor_spolki,
                start_date=START,
                end_date=END,
                fast_window=50,
                slow_window=200,
                ma_type='EMA',
                commission=0.0039
            )
            tester_ema.fetch_data()
            tester_ema.generate_signals()
            tester_ema.run_backtest()
            tester_ema.print_results()
            tester_ema.plot_equity()

            tester_fast = VectorizedBacktester(
                symbol=wybor_spolki,
                start_date=START,
                end_date=END,
                fast_window=10,
                slow_window=50,
                ma_type='SMA',
                commission=0.0039
            )
            tester_fast.fetch_data()
            tester_fast.generate_signals()
            tester_fast.run_backtest()
            tester_fast.print_results()
            tester_fast.plot_equity()

            print(f"\nZakończono analizę dla {wybor_spolki}. Możesz wpisać kolejną spółkę.")

        except Exception as e:
            print(f"\n[X] BŁĄD: Nie udało się przeprowadzić testu dla '{wybor_spolki}'.")
            print(f"Szczegóły techniczne: {e}")
            print("Upewnij się, że wpisałeś poprawny symbol.")