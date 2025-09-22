import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
import base64

# Set page configuration
st.set_page_config(
    page_title="CSV Data Visualizer",
    page_icon="📊",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        color: #ff7f0e;
        border-bottom: 2px solid #ff7f0e;
        padding-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Title and description
st.markdown('<h1 class="main-header">📊 CSV Data Visualization Dashboard</h1>', unsafe_allow_html=True)
st.markdown("""
Upload your CSV file and explore your data with interactive visualizations. 
You can view data samples, create various charts, and download visualizations as images.
""")

# Sidebar for file upload and controls
st.sidebar.header("📁 File Upload & Controls")

# File uploader
uploaded_file = st.sidebar.file_uploader("Choose a CSV file", type=['csv'])

# Initialize session state for data
if 'df' not in st.session_state:
    st.session_state.df = None

# Function to save plot as image
def save_plot_as_image(fig, filename):
    """Save matplotlib figure as image and return download link"""
    buffer = BytesIO()
    fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
    buffer.seek(0)
    
    # Create download button
    st.download_button(
        label=f"📥 Download {filename}",
        data=buffer.getvalue(),
        file_name=filename,
        mime="image/png"
    )

# Function to create sample data if no file is uploaded
def create_sample_data():
    """Create sample data for demonstration"""
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', periods=100, freq='D')
    data = {
        'Date': dates,
        'Sales': np.random.normal(1000, 200, 100),
        'Customers': np.random.poisson(50, 100),
        'Product_Category': np.random.choice(['Electronics', 'Clothing', 'Books', 'Home'], 100),
        'Region': np.random.choice(['North', 'South', 'East', 'West'], 100),
        'Temperature': np.random.normal(22, 8, 100)
    }
    return pd.DataFrame(data)

# Load data
if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.session_state.df = df
        st.sidebar.success(f"✅ File uploaded successfully!")
        st.sidebar.info(f"Rows: {len(df)}, Columns: {len(df.columns)}")
    except Exception as e:
        st.sidebar.error(f"Error loading file: {str(e)}")
        df = None
else:
    # Use sample data
    df = create_sample_data()
    st.session_state.df = df
    st.sidebar.info("📋 Using sample data. Upload your CSV to analyze your own data.")

if df is not None:
    # Data overview section
    st.markdown('<h2 class="section-header">🔍 Data Overview</h2>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Rows", len(df))
    with col2:
        st.metric("Total Columns", len(df.columns))
    with col3:
        st.metric("Numeric Columns", len(df.select_dtypes(include=[np.number]).columns))
    with col4:
        st.metric("Text Columns", len(df.select_dtypes(include=[object]).columns))
    
    # Sample data display
    st.markdown('<h3 class="section-header">📋 Data Sample</h3>', unsafe_allow_html=True)
    
    sample_size = st.slider("Number of rows to display", 5, min(50, len(df)), 10)
    sample_type = st.radio("Sample type", ["First rows", "Random sample", "Last rows"])
    
    if sample_type == "First rows":
        sample_df = df.head(sample_size)
    elif sample_type == "Random sample":
        sample_df = df.sample(n=min(sample_size, len(df)))
    else:
        sample_df = df.tail(sample_size)
    
    st.dataframe(sample_df, use_container_width=True)
    
    # Data Info
    with st.expander("📊 Detailed Data Information"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Column Data Types")
            dtypes_df = pd.DataFrame({
                'Column': df.dtypes.index,
                'Data Type': df.dtypes.values
            })
            st.dataframe(dtypes_df)
        
        with col2:
            st.subheader("Missing Values")
            missing_df = pd.DataFrame({
                'Column': df.columns,
                'Missing Count': df.isnull().sum().values,
                'Missing %': (df.isnull().sum().values / len(df) * 100).round(2)
            })
            st.dataframe(missing_df)
    
    # Visualization section
    st.markdown('<h2 class="section-header">📈 Data Visualizations</h2>', unsafe_allow_html=True)
    
    # Sidebar controls for visualization
    st.sidebar.markdown("### 🎨 Visualization Controls")
    
    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_columns = df.select_dtypes(include=[object]).columns.tolist()
    
    if numeric_columns:
        # Chart type selection
        chart_type = st.sidebar.selectbox(
            "Select Chart Type",
            ["Histogram", "Box Plot", "Scatter Plot", "Line Chart", "Bar Chart", "Correlation Heatmap"]
        )
        
        # Column selection based on chart type
        if chart_type in ["Histogram", "Box Plot"]:
            selected_column = st.sidebar.selectbox("Select Column", numeric_columns)
        elif chart_type == "Scatter Plot":
            x_column = st.sidebar.selectbox("X-axis", numeric_columns)
            y_column = st.sidebar.selectbox("Y-axis", [col for col in numeric_columns if col != x_column])
            color_column = st.sidebar.selectbox("Color by (optional)", ["None"] + categorical_columns)
        elif chart_type == "Line Chart":
            y_column = st.sidebar.selectbox("Y-axis", numeric_columns)
            x_column = st.sidebar.selectbox("X-axis (optional)", ["Index"] + df.columns.tolist())
        elif chart_type == "Bar Chart":
            if categorical_columns:
                x_column = st.sidebar.selectbox("Category Column", categorical_columns)
                y_column = st.sidebar.selectbox("Value Column", numeric_columns)
            else:
                st.sidebar.error("No categorical columns found for bar chart")
        
        # Create visualizations
        if chart_type == "Histogram":
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader(f"📊 Histogram - {selected_column}")
                fig, ax = plt.subplots(figsize=(10, 6))
                ax.hist(df[selected_column].dropna(), bins=30, alpha=0.7, color='skyblue', edgecolor='black')
                ax.set_xlabel(selected_column)
                ax.set_ylabel('Frequency')
                ax.set_title(f'Distribution of {selected_column}')
                ax.grid(True, alpha=0.3)
                st.pyplot(fig)
                save_plot_as_image(fig, f"histogram_{selected_column}.png")
            
            with col2:
                st.subheader("📊 Interactive Histogram (Plotly)")
                fig_plotly = px.histogram(df, x=selected_column, title=f'Distribution of {selected_column}')
                st.plotly_chart(fig_plotly, use_container_width=True)
        
        elif chart_type == "Box Plot":
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader(f"📦 Box Plot - {selected_column}")
                fig, ax = plt.subplots(figsize=(10, 6))
                ax.boxplot(df[selected_column].dropna())
                ax.set_ylabel(selected_column)
                ax.set_title(f'Box Plot of {selected_column}')
                ax.grid(True, alpha=0.3)
                st.pyplot(fig)
                save_plot_as_image(fig, f"boxplot_{selected_column}.png")
            
            with col2:
                if categorical_columns:
                    group_by = st.selectbox("Group by", ["None"] + categorical_columns)
                    if group_by != "None":
                        st.subheader(f"📦 Box Plot by {group_by}")
                        fig_plotly = px.box(df, y=selected_column, x=group_by)
                        st.plotly_chart(fig_plotly, use_container_width=True)
        
        elif chart_type == "Scatter Plot":
            st.subheader(f"🔍 Scatter Plot - {x_column} vs {y_column}")
            
            if color_column != "None":
                fig_plotly = px.scatter(df, x=x_column, y=y_column, color=color_column,
                                     title=f'{x_column} vs {y_column} (colored by {color_column})')
            else:
                fig_plotly = px.scatter(df, x=x_column, y=y_column,
                                     title=f'{x_column} vs {y_column}')
            
            st.plotly_chart(fig_plotly, use_container_width=True)
            
            # Matplotlib version for download
            fig, ax = plt.subplots(figsize=(10, 6))
            if color_column != "None" and color_column in categorical_columns:
                for category in df[color_column].unique():
                    mask = df[color_column] == category
                    ax.scatter(df.loc[mask, x_column], df.loc[mask, y_column], 
                             label=category, alpha=0.6)
                ax.legend()
            else:
                ax.scatter(df[x_column], df[y_column], alpha=0.6)
            ax.set_xlabel(x_column)
            ax.set_ylabel(y_column)
            ax.set_title(f'{x_column} vs {y_column}')
            ax.grid(True, alpha=0.3)
            save_plot_as_image(fig, f"scatter_{x_column}_vs_{y_column}.png")
        
        elif chart_type == "Line Chart":
            st.subheader(f"📈 Line Chart - {y_column}")
            
            if x_column == "Index":
                x_data = range(len(df))
                x_label = "Index"
            else:
                x_data = df[x_column]
                x_label = x_column
            
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.plot(x_data, df[y_column], linewidth=2, color='blue')
            ax.set_xlabel(x_label)
            ax.set_ylabel(y_column)
            ax.set_title(f'{y_column} over {x_label}')
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
            save_plot_as_image(fig, f"line_chart_{y_column}.png")
        
        elif chart_type == "Bar Chart" and categorical_columns:
            st.subheader(f"📊 Bar Chart - {y_column} by {x_column}")
            
            grouped_data = df.groupby(x_column)[y_column].mean().reset_index()
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig, ax = plt.subplots(figsize=(10, 6))
                ax.bar(grouped_data[x_column], grouped_data[y_column], color='lightcoral')
                ax.set_xlabel(x_column)
                ax.set_ylabel(f'Average {y_column}')
                ax.set_title(f'Average {y_column} by {x_column}')
                plt.xticks(rotation=45)
                ax.grid(True, alpha=0.3)
                st.pyplot(fig)
                save_plot_as_image(fig, f"bar_chart_{y_column}_by_{x_column}.png")
            
            with col2:
                fig_plotly = px.bar(grouped_data, x=x_column, y=y_column,
                                  title=f'Average {y_column} by {x_column}')
                st.plotly_chart(fig_plotly, use_container_width=True)
        
        elif chart_type == "Correlation Heatmap":
            st.subheader("🌡️ Correlation Heatmap")
            
            if len(numeric_columns) > 1:
                correlation_matrix = df[numeric_columns].corr()
                
                fig, ax = plt.subplots(figsize=(10, 8))
                sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0,
                           square=True, ax=ax)
                ax.set_title('Correlation Heatmap')
                st.pyplot(fig)
                save_plot_as_image(fig, "correlation_heatmap.png")
            else:
                st.warning("Need at least 2 numeric columns for correlation heatmap")
    
    # Statistical Summary
    st.markdown('<h2 class="section-header">📊 Statistical Summary</h2>', unsafe_allow_html=True)
    
    if numeric_columns:
        st.subheader("Numeric Columns Summary")
        st.dataframe(df[numeric_columns].describe(), use_container_width=True)
    
    if categorical_columns:
        st.subheader("Categorical Columns Summary")
        for col in categorical_columns[:3]:  # Show first 3 categorical columns
            st.write(f"**{col}** - Value Counts:")
            value_counts = df[col].value_counts().head(10)
            st.bar_chart(value_counts)
    
    # Download processed data
    st.markdown('<h2 class="section-header">💾 Download Data</h2>', unsafe_allow_html=True)
    
    csv_data = df.to_csv(index=False)
    st.download_button(
        label="📥 Download Full Dataset as CSV",
        data=csv_data,
        file_name="processed_data.csv",
        mime="text/csv"
    )
    
    # Sample download
    sample_csv = sample_df.to_csv(index=False)
    st.download_button(
        label="📥 Download Sample Data as CSV",
        data=sample_csv,
        file_name="sample_data.csv",
        mime="text/csv"
    )

else:
    st.error("Please upload a CSV file to begin analysis.")

# Footer
st.markdown("---")
st.markdown("Built with ❤️ using Streamlit, Pandas, Matplotlib, Seaborn, and Plotly")