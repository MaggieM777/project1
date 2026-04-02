import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import datetime

# Конфигурация на страницата
st.set_page_config(
    page_title="Визуализация на напрежение на каскади",
    page_icon="⚡",
    layout="wide"
)

# Заглавие
st.title("⚡ Мониторинг на напрежение на каскади")
st.markdown("---")

# Sidebar за настройки
with st.sidebar:
    st.header("📊 Настройки")
    
    # Избор на източник на данни
    data_source = st.radio(
        "Източник на данни:",
        ["Примерни данни", "Качване на CSV файл"]
    )
    
    st.markdown("---")
    
    # Настройки на визуализацията
    st.subheader("🎨 Настройки на графиката")
    show_grid = st.checkbox("Показване на мрежа", value=True)
    show_legend = st.checkbox("Показване на легенда", value=True)
    
    if data_source == "Примерни данни":
        num_cascades = st.slider("Брой каскади:", 2, 10, 5)
        time_points = st.slider("Брой времеви точки:", 50, 500, 100)

# Функция за генериране на примерни данни
def generate_sample_data(num_cascades, time_points):
    time = np.linspace(0, 24, time_points)  # 24 часа
    data = {}
    
    for i in range(1, num_cascades + 1):
        # Генериране на реалистични напрежения за всяка каскада
        base_voltage = 220 + (i - 1) * 10  # 220V, 230V, 240V, ...
        noise = np.random.normal(0, 5, time_points)
        trend = 2 * np.sin(2 * np.pi * time / 24)  # Дневен цикъл
        data[f'Каскада {i}'] = base_voltage + trend + noise
    
    df = pd.DataFrame(data)
    df.insert(0, 'Време', time)  # Добавяне на колоната 'Време' на първа позиция
    return df

# Функция за зареждане на CSV
def load_csv_data(uploaded_file):
    df = pd.read_csv(uploaded_file)
    return df

# Основно съдържание
tab1, tab2, tab3 = st.tabs(["📈 Графика", "📊 Таблица с данни", "📐 Статистика"])

with tab1:
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Зареждане на данни
        if data_source == "Примерни данни":
            df = generate_sample_data(num_cascades, time_points)
            st.success(f"✅ Генерирани примерни данни за {num_cascades} каскади")
        else:
            uploaded_file = st.file_uploader("Качи CSV файл", type=['csv'])
            if uploaded_file is not None:
                df = load_csv_data(uploaded_file)
                st.success("✅ Данните са заредени успешно")
            else:
                st.info("📁 Моля, качете CSV файл с колони 'Време' и напрежения за всяка каскада")
                st.stop()
        
        # Създаване на интерактивна графика с Plotly
        fig = make_subplots(
            rows=1, cols=1,
            subplot_titles=("Напрежение на каскадите във времето",)
        )
        
        # Добавяне на линии за всяка каскада
        for column in df.columns:
            if column != 'Време':
                fig.add_trace(
                    go.Scatter(
                        x=df['Време'],
                        y=df[column],
                        mode='lines',
                        name=column,
                        line=dict(width=2)
                    )
                )
        
        # Настройки на оформлението
        fig.update_layout(
            title="Мониторинг на напрежение",
            xaxis_title="Време (часове)",
            yaxis_title="Напрежение (V)",
            hovermode='x unified',
            showlegend=show_legend,
            height=600
        )
        
        fig.update_xaxes(showgrid=show_grid)
        fig.update_yaxes(showgrid=show_grid)
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📋 Информация")
        
        # Статистика за последните стойности
        if len(df) > 0:
            latest_values = {}
            for column in df.columns:
                if column != 'Време':
                    latest_values[column] = df[column].iloc[-1]
            
            st.write("**Актуални напрежения:**")
            for cascade, voltage in latest_values.items():
                color = "🟢" if 210 <= voltage <= 230 else "🟡" if 200 <= voltage <= 240 else "🔴"
                st.metric(cascade, f"{voltage:.1f} V", delta_color="normal")
                st.caption(f"{color} Норма: 220V ± 10%")
            
            st.markdown("---")
            st.write("**Легенда:**")
            st.write("🟢 Отлично (210-230V)")
            st.write("🟡 Допустимо (200-240V)")
            st.write("🔴 Критично (<200V или >240V)")

with tab2:
    st.subheader("📊 Таблица с данни")
    
    # Опции за показване на таблицата
    if len(df) > 0:
        show_rows = st.slider("Брой редове за показване:", 5, min(50, len(df)), min(10, len(df)))
        
        # Форматиране на таблицата
        display_df = df.copy()
        if 'Време' in display_df.columns:
            display_df['Време'] = display_df['Време'].round(2)
        
        st.dataframe(
            display_df.head(show_rows),
            use_container_width=True,
            height=400
        )
        
        # Бутон за изтегляне на данни
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Изтегли данните като CSV",
            data=csv,
            file_name=f"cascade_voltages_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    else:
        st.warning("Няма данни за показване")

with tab3:
    st.subheader("📐 Статистически анализ")
    
    if len(df) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Основни статистики:**")
            # Създаване на статистики само за числовите колони (без 'Време')
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if 'Време' in numeric_cols:
                numeric_cols.remove('Време')
            
            if numeric_cols:
                stats_df = df[numeric_cols].describe().round(2)
                st.dataframe(stats_df, use_container_width=True)
            else:
                st.warning("Няма числови данни за анализ")
        
        with col2:
            st.write("**Анализ на отклоненията:**")
            
            for column in df.columns:
                if column != 'Време' and pd.api.types.is_numeric_dtype(df[column]):
                    mean_val = df[column].mean()
                    std_val = df[column].std()
                    max_dev = df[column].max() - mean_val
                    min_dev = mean_val - df[column].min()
                    
                    st.write(f"**{column}:**")
                    st.write(f"📊 Средно: {mean_val:.1f} V")
                    st.write(f"📈 Стандартно отклонение: {std_val:.2f} V")
                    st.write(f"⬆️ Макс. отклонение нагоре: {max_dev:.1f} V")
                    st.write(f"⬇️ Макс. отклонение надолу: {min_dev:.1f} V")
                    st.markdown("---")
    else:
        st.warning("Няма данни за статистически анализ")

# Footer
st.markdown("---")
st.caption(f"🔧 Актуализирано: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M:%S')} | 📊 Данните са за примерни цели")
