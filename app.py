import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

st.set_page_config(page_title='AI Betting Engine (Kelly)', layout='wide')
st.title('🏟️ AI Betting Engine — Minimal + Kelly Optimization')

data_path = Path('data') / 'track_record.csv'

if not data_path.exists():
    st.error('data/track_record.csv not found.')
else:
    df = pd.read_csv(data_path, parse_dates=['date'])
    st.subheader('Raw Track Record')
    st.dataframe(df) df = df.sort_values('date')
    df['roi'] = df['profit'] / df['stake'].replace(0, np.nan)

    daily = df.groupby('date').agg(
        total_stake=('stake', 'sum'),
        total_profit=('profit', 'sum'),
    ).reset_index()
    daily['roi'] = daily['total_profit'] / daily['total_stake'].replace(0, np.nan)

    st.subheader('Daily ROI')
    st.line_chart(daily.set_index('date')['roi'])

    total_stake = df['stake'].sum()
    total_profit = df['profit'].sum()
    roi = total_profit / total_stake if total_stake > 0 else 0.0
    win_rate = (df['profit'] > 0).mean() if len(df) > 0 else 0.0

    col1, col2 = st.columns(2)
    col1.metric('Total ROI', f'{roi:.2%}')
    col2.metric('Win Rate', f'{win_rate:.2%}')
st.subheader('Kelly Edge & Fraction per Bet')

    df['p'] = df['implied_prob'].clip(0.0001, 0.9999)
    df['b'] = df['odds'] - 1.0
    df['q'] = 1.0 - df['p']

    df['kelly_fraction'] = (df['b'] * df['p'] - df['q']) / df['b']
    df['kelly_fraction'] = df['kelly_fraction'].fillna(0.0)

    df['fair_prob'] = 1.0 / df['odds']
    df['edge'] = df['p'] - df['fair_prob']

    st.dataframe(
        df[['date','sport','bet_id','odds','implied_prob','fair_prob','edge',
            'kelly_fraction','stake','profit']]
    )
st.subheader('Kelly‑Based Suggested Stakes')

    bankroll = st.number_input('Bankroll', min_value=100.0, value=1000.0)
    cap = st.slider('Cap Kelly fraction', 0.0, 1.0, 0.25)

    df['kelly_capped'] = df['kelly_fraction'].clip(0, cap)
    df['suggested_stake'] = bankroll * df['kelly_capped']

    st.dataframe(
        df[['date','sport','bet_id','edge','kelly_fraction','kelly_capped','suggested_stake']]
    )

