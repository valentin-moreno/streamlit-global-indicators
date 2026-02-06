import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np
import warnings

warnings.filterwarnings('ignore')

#Configuración de la página 
st.set_page_config(page_title='Análisis de población',page_icon=':bar_chart:',layout='wide')
st.title(' ')
st.title(':bar_chart: Análisis Poblacional')
st.markdown('<style>div.block-container(padding-top-1rem;)</style>',unsafe_allow_html=True)

#Conectar datos
df_paises=pd.read_excel('data/paises.xlsx')
df_countries=pd.read_excel('data/countries.xlsx')
df_rate=pd.read_excel('data/infant_death_rate.xlsx')
df_life=pd.read_excel('data/life_expectancy.xlsx')
df_population=pd.read_excel('data/population.xlsx')
#st.write(df_population)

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
c1,c2=st.columns([30,70])
with c1:
    st.write(df_4[['Pais','Continente','Población']])
with c2:
    fig = px.treemap(df_4, values='Población', path=['Continente','Pais'],
                     hover_data=['Población', 'Mortalidad Infantil'])
    fig.update_layout()
    st.plotly_chart(fig, use_container_width=True)

fig = px.scatter_geo(df_4,size = 'Población', locations= 'Codigo Pais',
                     color='Continente')    
fig.update_layout()
st.plotly_chart(fig, use_container_width=True)