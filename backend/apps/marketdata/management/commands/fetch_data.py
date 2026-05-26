import re
from datetime import date, datetime

from django.core.management.base import BaseCommand, CommandError

from apps.marketdata.models import DailyPrice


class Command(BaseCommand):
    help = '拉取股票历史日线数据并存入数据库\n\n使用方式:\n  python manage.py fetch_data AAPL              # yfinance 拉取美股\n  python manage.py fetch_data 600036            # akshare 拉取A股\n  python manage.py fetch_data AAPL 600036        # 支持多股票\n  python manage.py fetch_data AAPL --start 2024-01-01 --end 2024-12-31'

    def add_arguments(self, parser):
        parser.add_argument('symbols', nargs='+', type=str, help='股票代码，支持中文A股(600036)和美股(AAPL)')
        parser.add_argument('--start', type=str, default=None, help='开始日期 YYYY-MM-DD，默认最近1年')
        parser.add_argument('--end', type=str, default=None, help='结束日期 YYYY-MM-DD，默认今天')

    def handle(self, *args, **options):
        symbols = options['symbols']
        start_date = options['start']
        end_date = options['end']
        today = date.today()

        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        else:
            end_date = today

        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        else:
            start_date = end_date.replace(year=end_date.year - 1)

        if start_date > end_date:
            raise CommandError('开始日期不能晚于结束日期')

        for symbol in symbols:
            self.stdout.write(f'\n正在处理: {symbol}')
            try:
                df = self._fetch(symbol, start_date, end_date)
                if df is None or df.empty:
                    self.stdout.write(self.style.WARNING(f'  {symbol} 未拉取到数据'))
                    continue

                count_created, count_updated = self._save(symbol.upper(), df)
                self.stdout.write(self.style.SUCCESS(
                    f'  {symbol} 完成: 新增 {count_created} 条, 更新 {count_updated} 条'
                ))
            except Exception as e:
                self.stderr.write(self.style.ERROR(f'  {symbol} 失败: {e}'))

    # ---------- 数据源 ----------

    def _fetch(self, symbol, start_date, end_date):
        if self._is_a_share(symbol):
            return self._fetch_akshare(symbol, start_date, end_date)
        return self._fetch_yfinance(symbol, start_date, end_date)

    def _is_a_share(self, symbol):
        if re.match(r'^\d{6}$', symbol):
            return True
        if re.search(r'\.(SZ|SS|SH|BJ)$', symbol, re.IGNORECASE):
            return True
        return False

    def _fetch_yfinance(self, symbol, start_date, end_date):
        import yfinance as yf

        ticker = yf.Ticker(symbol)
        hist = ticker.history(start=start_date, end=end_date)

        if hist.empty:
            return None

        hist = hist.reset_index()
        hist = hist.rename(columns={
            'Date': 'date',
            'Open': 'open',
            'High': 'high',
            'Low': 'low',
            'Close': 'close',
        })

        if 'Date' in hist.columns:
            hist['date'] = hist['Date'].dt.date

        hist.rename(columns={
            'Adj Close': 'adj_close' if 'Adj Close' in hist.columns else 'adj_close',
        }, inplace=True)

        return hist

    def _fetch_akshare(self, symbol, start_date, end_date):
        import akshare as ak
        import pandas as pd

        code = re.sub(r'\.(SZ|SS|SH|BJ)$', '', symbol, flags=re.IGNORECASE)

        df = ak.stock_zh_a_hist(
            symbol=code,
            period='daily',
            start_date=start_date.strftime('%Y%m%d'),
            end_date=end_date.strftime('%Y%m%d'),
            adjust='qfq',
        )

        if df is None or df.empty:
            return None

        df = df.rename(columns={
            '日期': 'date',
            '开盘': 'open',
            '最高': 'high',
            '最低': 'low',
            '收盘': 'close',
            '成交量': 'volume',
        })

        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date']).dt.date

        if 'adj_close' not in df.columns:
            df['adj_close'] = df['close']

        return df

    # ---------- 入库 ----------

    def _save(self, symbol, df):
        import pandas as pd

        created = 0
        updated = 0
        records = []

        for _, row in df.iterrows():
            records.append(DailyPrice(
                symbol=symbol,
                date=row['date'] if isinstance(row['date'], date) else pd.Timestamp(row['date']).date(),
                open=row['open'],
                high=row['high'],
                low=row['low'],
                close=row['close'],
                adj_close=row.get('adj_close', row['close']),
                volume=int(row['volume']) if pd.notna(row['volume']) else 0,
            ))

        if not records:
            return 0, 0

        existing_dates = set(
            DailyPrice.objects.filter(
                symbol=symbol,
                date__in=[r.date for r in records],
            ).values_list('date', flat=True)
        )

        for record in records:
            if record.date in existing_dates:
                DailyPrice.objects.filter(symbol=symbol, date=record.date).update(
                    open=record.open,
                    high=record.high,
                    low=record.low,
                    close=record.close,
                    adj_close=record.adj_close,
                    volume=record.volume,
                )
                updated += 1
            else:
                record.save()
                created += 1

        return created, updated
