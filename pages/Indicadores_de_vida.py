import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np
import warnings

warnings.filterwarnings('ignore')

#Configuración de la página 
st.set_page_config(page_title='Análisis de Mortalidad Infantil y Expectativa de Vida en el Mundo',page_icon=':bar_chart:',layout='wide')
st.title(' ')
st.title(':bar_chart: Análisis de Mortalidad Infantil y Expectativa de Vida del Mundo')
st.markdown('<style>div.block-container(padding-top-1rem;)</style>',unsafe_allow_html=True)

#Conectar datos
df_paises=pd.read_excel('data/paises.xlsx')
df_countries=pd.read_excel('data/countries.xlsx')
df_rate=pd.read_excel('data/infant_death_rate.xlsx')
df_life=pd.read_excel('data/life_expectancy.xlsx')
df_population=pd.read_excel('data/population.xlsx')

#Union de dataframes para construir los gráficos
df_report=df_population.merge(df_countries, how='inner', left_on='Country',right_on='Country')
df_report=df_report.merge(df_paises, how='inner', left_on='Country Code',right_on='Codigo Pais')
df_report=df_report.merge(df_rate, how='inner', left_on='Country',right_on='Country')
df_report=df_report.merge(df_life, how='inner', left_on='Country',right_on='Country')
df_report=df_report[['Codigo Pais','Continente','Pais','Population','Infant mortality','Life Expectancy']]
df_report.rename(columns={'Population':'Población',
                          'Infant mortality':'Mortalidad Infantil',
                          'Life Expectancy':'Expectativa de Vida'},inplace=True)

df_report['Rango Poblacion'] = pd.cut(x=df_report['Población'],bins=[0,1e6, 10e6,100e6,np.inf],
                                      labels = ['0 - 1M', '1M - 10M', '10M - 100M', '+100M'])
df_report['Rango Mortalidad'] = pd.cut(x = df_report['Mortalidad Infantil'],
                                       bins = [0, 10, 25, 50, np.inf],
                                       labels = ['0 - 10', '10 - 25', '25 - 50', '+50'])
df_report['Rango Expectativa'] = pd.cut(x = df_report['Expectativa de Vida'],
                                        bins = [0, 60, 70, 80, np.inf],
                                        labels = ['0 - 60', '60 - 70', '70 - 80', '+80'])

#filtros
st.sidebar.header('Filtros de Selección')
continente = st.sidebar.multiselect('Continente:', np.sort(df_report['Continente'].unique()))

if not continente:
    df_1=df_report.copy()
else:
    df_1=df_report[df_report['Continente'].isin(continente)]

poblacion=st.sidebar.multiselect('Rango Poblacional:',np.sort(df_1['Rango Poblacion'].unique()))
mortalidad=st.sidebar.multiselect('Rango Mortalidad Infantil: ', np.sort(df_1['Rango Mortalidad'].unique()))
edad=st.sidebar.multiselect('Rango Expectativa de Vida: ', np.sort(df_1['Rango Expectativa'].unique()))

if not poblacion:
    df_2 = df_1.copy()
else:
    df_2 = df_1[df_1['Rango Poblacion'].isin(poblacion)]

if not mortalidad:
    df_3=df_2.copy()
else:    
    df_3 = df_2[df_2['Rango Mortalidad'].isin(mortalidad)]

if not edad:
    df_4=df_3.copy()
else:    
    df_4 = df_3[df_3['Rango Expectativa'].isin(edad)]

#Paneles de informe 
c1,c2=st.columns(2)
with c1:
    fig = px.scatter(
        df_4,
        x='Mortalidad Infantil',
        y='Expectativa de Vida',
        size='Población',
        color='Continente',
        hover_name='Pais',
        size_max=50,
        title='Mortalidad Infantil, Expectativa de Vida, Población por Pais y Continente',
        labels={
            'Expectativa de Vida': 'Expectativa de Vida',
            'Mortalidad Infantil': 'Mortalidad Infantil',
            'Población': 'Población'
        }
    )
    fig.update_layout(
        xaxis=dict(showgrid=True),
        yaxis=dict(showgrid=True),
        dragmode='pan',  
    )

    st.plotly_chart(fig, use_container_width=True, config={
        'scrollZoom': True 
    })

with c2:    
    # Mapa 1: burbuja según Mortalidad Infantil
    fig_mortalidad = px.scatter_geo(
        df_4,
        locations="Codigo Pais",
        color="Continente",
        hover_name="Pais",
        size="Mortalidad Infantil",
        size_max=20,
        title="Mapa de Mortalidad Infantil",
        hover_data={"Población": True, "Mortalidad Infantil": True, "Codigo Pais": False}
    )

    st.plotly_chart(fig_mortalidad, use_container_width=True)

with c1:
    # Mapa 2: burbuja según Expectativa de vida
    fig_vida = px.scatter_geo(
            df_4,
            locations="Codigo Pais",  
            color="Continente",
            hover_name="Pais",
            size="Expectativa de Vida",
            size_max=15,
            title="Mapa de Expectativa de Vida",
            hover_data={"Población": True, "Expectativa de Vida": True, "Codigo Pais": False}
            )

    st.plotly_chart(fig_vida, use_container_width=True)

with c2:

    df_tabla = df_4.groupby('Pais').agg({
        'Población': 'sum',
        'Expectativa de Vida': 'mean',
        'Mortalidad Infantil': 'mean'
    }).reset_index()

    total_poblacion = df_4['Población'].sum() 
    total_esperanza = df_4['Expectativa de Vida'].mean()  
    total_mortalidad = df_4['Mortalidad Infantil'].mean()  

    fila_total = pd.DataFrame({
        'Pais': ['Total'],
        'Población': [total_poblacion],  
        'Expectativa de Vida': [total_esperanza],  
        'Mortalidad Infantil': [total_mortalidad]  
    })

    df_tabla = pd.concat([df_tabla, fila_total], ignore_index=True)

    st.subheader("Resumen por País")
    st.dataframe(
        df_tabla.style
        .background_gradient(subset=['Expectativa de Vida'], cmap='Reds_r')
        .background_gradient(subset=['Mortalidad Infantil'], cmap='Reds')
        .format({'Población': '{:,.0f}','Expectativa de Vida': '{:.2f}','Mortalidad Infantil': '{:.2f}'}),hide_index=True)