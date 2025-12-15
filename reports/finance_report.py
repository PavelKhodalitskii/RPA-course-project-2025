from datetime import datetime, timedelta
from pathlib import Path
import copy

import plotly.graph_objects as go
from jinja2 import Environment, FileSystemLoader
import pandas as pd
from weasyprint import HTML

from reports.base import BaseReport
from reports.data import ReportData
from config import config


class FinanceReport(BaseReport):
    TEMPLATE_NAME = "finance_report.html"
    INCLUDE_TEMPLATE_NAME = Path("includes") / "finance.html"

    def __init__(self, data: ReportData, period: tuple = None):
        super().__init__(data)

        self._processed_data = None
        self._figures = {}

        if not period:
            self._period = (datetime.now() - timedelta(days=30), datetime.now())
        else:
            self._period = period
        
    def _preprocess_data(self):
        df = self.data.copy()
        
        df = df[df['STAGE_ID'] == 'WON']
    
        df['CLOSEDATE'] = pd.to_datetime(df['CLOSEDATE'], format="ISO8601")
        df['Дата поступления'] = pd.to_datetime(df['Дата поступления'], format="%d.%m.%Y")
        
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
        
        self._report_data = {
            'figures': self._figures,
            'summary': summary,
            'data': df
        }

        return self._report_data
    
    def _figure_to_inline_svg(self, fig: go.Figure) -> str:
        """Convert Plotly figure to inline SVG string (without XML declaration)."""
        svg_bytes = fig.to_image(format="svg")
        svg_str = svg_bytes.decode("utf-8")
        # Remove XML declaration if present
        if svg_str.startswith("<?xml"):
            svg_str = svg_str.split("?>", 1)[-1].lstrip()
        return svg_str

    def include(self) -> dict:
        report_data = copy.deepcopy(self.report_data)

        for fig_name, figure in self.report_data['figures'].items():
            report_data['figures'][fig_name] = self._figure_to_inline_svg(figure)

        return {
            "template_name": str(self.INCLUDE_TEMPLATE_NAME),
            "report_data": report_data
        }

    def to_html(self) -> str:
        report_data = copy.deepcopy(self.report_data)

        for fig_name, figure in self.report_data['figures'].items():
            report_data['figures'][fig_name] = self._figure_to_inline_svg(figure)

        template_env = Environment(
            loader=FileSystemLoader(config.REPORTS_TEMPLATE_DIR),
            autoescape=True
        )
        template = template_env.get_template(self.TEMPLATE_NAME)

        return template.render(title=self.title, report_data=report_data)

    def to_pdf(self) -> bytes:
        html_string = self.to_html()
        
        try:
            html = HTML(string=html_string)
            pdf_bytes = html.write_pdf()
            return pdf_bytes
        except Exception as e:
            raise Exception(f"Не удалось создать PDF: {e}")
    
    def _create_profit_by_brand_chart(self, df):
        profit_by_brand = df.groupby('Бренд')['Прибыль'].sum().sort_values(ascending=False).reset_index()
        
        # Используем go.Figure вместо px.pie для большей контроля (необязательно, но совместимо)
        fig = go.Figure(data=[go.Pie(
            labels=profit_by_brand['Бренд'],
            values=profit_by_brand['Прибыль'],
            name='Прибыль по брендам',
            marker_colors=px_colors_qualitative_set3(len(profit_by_brand))
        )])
        
        fig.update_traces(
            textposition='inside',
            textinfo='percent+label',
            hovertemplate='<b>%{label}</b><br>Прибыль: %{value:,.0f} руб.<br>Доля: %{percent}'
        )
        
        fig.update_layout(
            title='Распределение прибыли по брендам',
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
        
        fig.update_yaxes(tickformat=",.0f")
        
        self._figures['profit_trend'] = fig
    
    def _create_margin_by_country_chart(self, df):
        margin_by_country = df.groupby('Страна вывоза').agg({
            'Маржинальность': 'mean',
            'Прибыль': 'sum',
            'OPPORTUNITY': 'sum'
        }).round(2).sort_values('Маржинальность', ascending=False).reset_index()
        
        fig = go.Figure(data=go.Bar(
            x=margin_by_country['Страна вывоза'],
            y=margin_by_country['Маржинальность'],
            text=margin_by_country['Маржинальность'].apply(lambda x: f"{x:.1f}%"),
            textposition='outside',
            marker_color=margin_by_country['Маржинальность'],
            marker_colorscale='Viridis',
            customdata=margin_by_country['Прибыль'].values,
            hovertemplate='<b>%{x}</b><br>Маржинальность: %{y:.1f}%<br>Прибыль: %{customdata:,.0f} руб.<extra></extra>'
        ))
        
        fig.update_layout(
            title='Средняя маржинальность по странам импорта',
            xaxis_title='Страна импорта',
            yaxis_title='Маржинальность (%)',
            showlegend=False,
            height=500
        )
        
        fig.update_yaxes(tickformat=".1f")
        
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

    @property
    def period(self):
        return self._period
    
    @property
    def title(self):
        if self._period:
            start = self._period[0].strftime('%d.%m.%Y')
            end = self._period[1].strftime('%d.%m.%Y')
            return f"Финансовый отчет за период с {start} по {end}"
        return "Финансовый отчет"


# Вспомогательная функция для имитации px.colors.qualitative.Set3
def px_colors_qualitative_set3(n):
    # Первые 12 цветов из Set3 (можно расширить при необходимости)
    set3 = [
        '#8DD3C7', '#FFFFB3', '#BEBADA', '#FB8072', '#80B1D3', '#FDB462',
        '#B3DE69', '#FCCDE5', '#D9D9D9', '#BC80BD', '#CCEBC5', '#FFED6F'
    ]
    return [set3[i % len(set3)] for i in range(n)]