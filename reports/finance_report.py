from datetime import datetime

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from jinja2 import Environment, FileSystemLoader
import pandas as pd

from reports.base import BaseReport


class FinanceReport(BaseReport):
    def __init__(self, data, template_dir, template_name):
        super().__init__(data)
        self._processed_data = None
        self._template_dir = template_dir
        self._template_name = template_name
        self._figures = {}
        
    def _preprocess_data(self):
        df = self.data.copy()
        
        df = df[df['STAGE_ID'] == 'WON']
    
        df['CLOSEDATE'] = pd.to_datetime(df['CLOSEDATE'])
        df['Дата поступления'] = pd.to_datetime(df['Дата поступления'])
        
        df['Прибыль'] = df['OPPORTUNITY'] - df['Закупочная цена']
        df['Маржинальность'] = (df['Прибыль'] / df['OPPORTUNITY']) * 100
        df['Месяц'] = df['CLOSEDATE'].dt.to_period('M').astype(str)
        
        df['Бренд'] = df['Бренд'].fillna('Не указан')
        df['Страна вывоза'] = df['Страна вывоза'].fillna('Не указана')
        
        self._processed_data = df
        return df
    
    def generate(self):
        df = self._preprocess_data()
        
        self._create_profit_by_brand_chart(df)
        self._create_profit_trend_chart(df)
        self._create_margin_by_country_chart(df)
        
        summary = self._generate_summary(df)
        
        self._report = {
            'figures': self._figures,
            'summary': summary,
            'data': df
        }
    
    def to_html(self):
        if not self._report:
            raise RuntimeError("The report was not generated. Call generate() method and then run to_html()")

        template_env = Environment(
            loader=FileSystemLoader(self._template_dir),
            autoescape=True
        )
        template = template_env.get_template(self._template_name)
        return template.render(self._report)

    def _create_profit_by_brand_chart(self, df):
        profit_by_brand = df.groupby('Бренд')['Прибыль'].sum().sort_values(ascending=False)
        
        fig = px.pie(
            values=profit_by_brand.values,
            names=profit_by_brand.index,
            title='Распределение прибыли по брендам',
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        
        fig.update_traces(
            textposition='inside',
            textinfo='percent+label',
            hovertemplate='<b>%{label}</b><br>Прибыль: %{value:,.0f} руб.<br>Доля: %{percent}'
        )
        
        fig.update_layout(
            showlegend=False,
            height=500
        )
        
        self._figures['profit_by_brand'] = fig
    
    def _create_profit_trend_chart(self, df):
        monthly_profit = df.groupby('Месяц').agg({
            'Прибыль': 'sum',
            'OPPORTUNITY': 'sum',
            'Закупочная цена': 'sum'
        }).reset_index()
        
        monthly_profit['Месяц'] = pd.to_datetime(monthly_profit['Месяц'])
        monthly_profit = monthly_profit.sort_values('Месяц')
        monthly_profit['Месяц_текст'] = monthly_profit['Месяц'].dt.strftime('%b %Y')
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=monthly_profit['Месяц_текст'],
            y=monthly_profit['Прибыль'],
            mode='lines+markers',
            name='Прибыль',
            line=dict(color='#2E86AB', width=3),
            marker=dict(size=8)
        ))
        
        fig.add_trace(go.Scatter(
            x=monthly_profit['Месяц_текст'],
            y=monthly_profit['OPPORTUNITY'],
            mode='lines+markers',
            name='Выручка',
            line=dict(color='#A23B72', width=2, dash='dot'),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            title='Динамика прибыли и выручки по месяцам',
            xaxis_title='Месяц',
            yaxis_title='Сумма (руб)',
            hovermode='x unified',
            height=500
        )
        
        fig.update_yaxis(tickformat=",.0f")
        
        self._figures['profit_trend'] = fig
    
    def _create_margin_by_country_chart(self, df):
        margin_by_country = df.groupby('Страна вывоза').agg({
            'Маржинальность': 'mean',
            'Прибыль': 'sum',
            'OPPORTUNITY': 'sum'
        }).round(2).sort_values('Маржинальность', ascending=False)
        
        fig = px.bar(
            margin_by_country,
            x=margin_by_country.index,
            y='Маржинальность',
            title='Средняя маржинальность по странам импорта',
            color='Маржинальность',
            color_continuous_scale='Viridis',
            text='Маржинальность'
        )
        
        fig.update_traces(
            texttemplate='%{text:.1f}%',
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>Маржинальность: %{y:.1f}%<br>Прибыль: %{customdata:,.0f} руб.',
            customdata=margin_by_country['Прибыль'].values
        )
        
        fig.update_layout(
            xaxis_title='Страна импорта',
            yaxis_title='Маржинальность (%)',
            showlegend=False,
            height=500
        )
        
        fig.update_yaxis(tickformat=".1f")
        
        self._figures['margin_by_country'] = fig
    
    def _generate_summary(self, df):
        total_profit = df['Прибыль'].sum()
        total_revenue = df['OPPORTUNITY'].sum()
        total_cost = df['Закупочная цена'].sum()
        avg_margin = df['Маржинальность'].mean()
        
        top_brands = df.groupby('Бренд')['Прибыль'].sum().nlargest(3)
        
        top_countries = df.groupby('Страна вывоза')['Маржинальность'].mean().nlargest(3)
        
        summary = {
            'total_profit': total_profit,
            'total_revenue': total_revenue,
            'total_cost': total_cost,
            'avg_margin': avg_margin,
            'deal_count': len(df),
            'top_brands': top_brands.to_dict(),
            'top_countries': top_countries.to_dict(),
            'period': {
                'start': df['CLOSEDATE'].min().strftime('%d.%m.%Y'),
                'end': df['CLOSEDATE'].max().strftime('%d.%m.%Y')
            }
        }
        
        return summary
    
    def _format_top_list(self, data, suffix):
        items = []
        for item, value in data.items():
            if suffix == 'руб.':
                formatted_value = f"{value:,.0f} {suffix}"
            else:
                formatted_value = f"{value:.1f}{suffix}"
            items.append(f"<div>{item}: <strong>{formatted_value}</strong></div>")
        return "".join(items)
    
    def _get_plotly_js(self, figures):
        js_code = []
        
        for fig_name, fig in figures.items():
            js_code.append(f"Plotly.newPlot('{fig_name}', {fig.to_json()});")
        
        return "\n".join(js_code)