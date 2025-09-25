import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
from textblob import TextBlob
import os
import base64
from io import BytesIO
from tkinter import filedialog, messagebox
from flask import Flask, render_template, request, send_file


# Initialize Flask app
app = Flask(__name__)

# Function to save the visualizations and return HTML links
def analyze_customer_feedback(file_path):
    try:
        # Load the Excel file
        data = pd.read_excel(file_path)
        data.columns = [col.strip().replace(" ", "_").upper() for col in data.columns]
        data_cleaned = data.dropna(subset=['CUSTOMER_SERVICE', 'PRODUCT_QUALITY', 'VALUE_FOR_MONEY'])
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load file: {e}")
        return []

    # Visualization styles
    sns.set(style="whitegrid", palette="muted", font_scale=1.2)
    img_paths = []

    # Visualization 1: Customer Service Feedback Distribution
    fig1 = plt.figure(figsize=(8, 6))
    sns.countplot(x="CUSTOMER_SERVICE", data=data_cleaned,
                  order=data_cleaned["CUSTOMER_SERVICE"].value_counts().index)
    plt.title("Customer Service Feedback Distribution")
    plt.xlabel("Customer Service Feedback")
    plt.ylabel("Count")
    plt.xticks(rotation=45)
    img_paths.append(save_plot_as_image(fig1))

    # Visualization 2: Product Quality Ratings Distribution
    fig2 = plt.figure(figsize=(8, 6))
    sns.countplot(x="PRODUCT_QUALITY", data=data_cleaned, palette="viridis")
    plt.title("Product Quality Ratings Distribution")
    plt.xlabel("Product Quality (Rating)")
    plt.ylabel("Count")
    img_paths.append(save_plot_as_image(fig2))

    # Visualization 3: Value for Money Feedback Distribution
    fig3 = plt.figure(figsize=(8, 6))
    sns.countplot(x="VALUE_FOR_MONEY", data=data_cleaned,
                  order=data_cleaned["VALUE_FOR_MONEY"].value_counts().index)
    plt.title("Value for Money Feedback Distribution")
    plt.xlabel("Value for Money Feedback")
    plt.ylabel("Count")
    plt.xticks(rotation=45)
    img_paths.append(save_plot_as_image(fig3))

    # Visualization 4: Average Product Quality by Customer Service Level
    avg_quality_by_service = data_cleaned.groupby('CUSTOMER_SERVICE')['PRODUCT_QUALITY'].mean().sort_values()
    fig4 = plt.figure(figsize=(8, 6))
    sns.barplot(x=avg_quality_by_service.index, y=avg_quality_by_service.values, palette="coolwarm")
    plt.title("Average Product Quality by Customer Service Level")
    plt.xlabel("Customer Service Level")
    plt.ylabel("Average Product Quality")
    plt.xticks(rotation=45)
    img_paths.append(save_plot_as_image(fig4))

    # Visualization 5: Word Cloud for Additional Comments
    if "IS_THERE_ANYTHING_YOU'D_LIKE_TO_ADD?" in data_cleaned.columns:
        all_comments = ' '.join(data_cleaned["IS_THERE_ANYTHING_YOU'D_LIKE_TO_ADD?"].dropna().astype(str))
        wordcloud = WordCloud(width=800, height=400, background_color='white').generate(all_comments)
        fig5 = plt.figure(figsize=(10, 6))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.title('Word Cloud of Customer Comments', fontsize=16)
        img_paths.append(save_plot_as_image(fig5))

    # Visualization 6: Sentiment Analysis of Comments
    if "IS_THERE_ANYTHING_YOU'D_LIKE_TO_ADD?" in data_cleaned.columns:
        data_cleaned['SENTIMENT'] = data_cleaned["IS_THERE_ANYTHING_YOU'D_LIKE_TO_ADD?"].dropna().apply(
            lambda text: 'Positive' if TextBlob(text).sentiment.polarity > 0 else
            'Negative' if TextBlob(text).sentiment.polarity < 0 else 'Neutral')

        fig6 = plt.figure(figsize=(8, 6))
        sns.countplot(x='SENTIMENT', data=data_cleaned, palette='Set2',
                      order=['Positive', 'Neutral', 'Negative'])
        plt.title('Sentiment Distribution of Comments')
        plt.xlabel('Sentiment')
        plt.ylabel('Count')
        img_paths.append(save_plot_as_image(fig6))

    return img_paths

# Function to save the plot as a PNG image and return the path
def save_plot_as_image(fig):
    if not os.path.exists("static"):
        os.makedirs("static")

    image_path = os.path.join("static", f"plot_{len(os.listdir('static'))}.png")
    print("Saving image:", image_path)

    fig.savefig(image_path)
    plt.close(fig)
    return image_path


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    try:
        file = request.files['file']
        print("File received:", file.filename)

        img_paths = analyze_customer_feedback(file)
        print("Generated image paths:", img_paths)

        return render_template('visualizations.html', img_paths=img_paths)

    except Exception as e:
        print("Upload route error:", e)
        return "An error occurred during upload or analysis."


if __name__ == '__main__':
    app.debug = True
    app.run(debug=True)

