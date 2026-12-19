
import sys
import os
import pandas as pd
import numpy as np
from scipy import stats
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QGridLayout, QPushButton, QLabel, QFileDialog,
    QTableWidget, QTableWidgetItem, QStackedWidget,
    QFrame, QMessageBox, QHeaderView,
    QComboBox, QLineEdit, QScrollArea
)

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class Statify(QMainWindow):


    def __init__(self):
        super().__init__()

        self.df = None
        self.test_results = {}
        self.recent_activities = []

        self.setWindowTitle("Statify | Statistical Analysis")
        self.resize(1250, 780)

       
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #F7F6FC;
                color: #302B40;
                font-family: Segoe UI;
            }

            QFrame#Sidebar {
                background-color: #29243D;
                border-right: 1px solid #39334F;
            }

            QLabel#Logo {
                color: #D9D0F2;
                font-size: 28px;
                font-weight: bold;
            }

            QPushButton {
                background-color: transparent;
                color: #EAE6F5;
                border: none;
                border-radius: 9px;
                padding: 12px;
                text-align: left;
                font-size: 13px;
            }

            QPushButton:hover {
                background-color: #49415F;
                color: #FFFFFF;
            }

            QPushButton#Primary {
                background-color: #8875C7;
                color: white;
                font-weight: bold;
                text-align: center;
                border-radius: 10px;
                padding: 12px;
            }

            QPushButton#Primary:hover {
                background-color: #7460B5;
            }

            QFrame#Card {
                background-color: #FFFFFF;
                border: 1px solid #E8E4F0;
                border-radius: 15px;
            }

            QLabel {
                color: #302B40;
            }

            QLineEdit, QComboBox {
                background-color: #FFFFFF;
                color: #302B40;
                border: 1px solid #DDD6EB;
                border-radius: 9px;
                padding: 9px;
            }

            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #8875C7;
            }

            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #F8F6FC;
                color: #302B40;
                gridline-color: #EAE6F2;
                border: 1px solid #E8E4F0;
                border-radius: 10px;
            }

            QHeaderView::section {
                background-color: #E6DFF5;
                color: #302B40;
                padding: 10px;
                border: none;
                font-weight: bold;
            }

            QScrollArea {
                background-color: #F7F6FC;
                border: none;
            }
        """)

        self.setup_ui()

   
    def setup_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(235)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(18, 25, 18, 20)

        logo = QLabel("Statify.")
        logo.setObjectName("Logo")
        side_layout.addWidget(logo)

        subtitle = QLabel("STATISTICAL SOFTWARE")
        subtitle.setStyleSheet(
            "color:#94A3B8; font-size:10px; letter-spacing:1px;"
        )
        side_layout.addWidget(subtitle)

        side_layout.addSpacing(35)

        menu_items = [
            "Dashboard",
            "Data Management",
            "Descriptive Statistics",
            "Hypothesis Testing",
            "Correlation & Regression",
            "Data Visualization",
            "Export Reports",
            "About Statify"
        ]

        for item in menu_items:
            button = QPushButton("   " + item)
            button.clicked.connect(
                lambda checked=False, name=item: self.show_section(name)
            )
            side_layout.addWidget(button)

        side_layout.addStretch()

        version = QLabel("Statify v1.0\nMade for Data Analysis")
        version.setStyleSheet("color:#94A3B8; font-size:11px;")
        side_layout.addWidget(version)

        # Main content
        self.stack = QStackedWidget()

        self.dashboard = self.create_dashboard()
        self.data_page = self.create_data_page()
        self.test_page = self.create_test_page()
        self.correlation_page = self.create_correlation_page()
        self.visualization_page = self.create_visualization_page()
        self.export_page = self.create_export_page()
        self.about_page = self.create_about_page()

        self.stack.addWidget(self.dashboard)
        self.stack.addWidget(self.data_page)
        self.stack.addWidget(self.test_page)
        self.stack.addWidget(self.correlation_page)
        self.stack.addWidget(self.visualization_page)
        self.stack.addWidget(self.export_page)
        self.stack.addWidget(self.about_page)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack)

    def create_dashboard(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(20)

        title = QLabel("Welcome to Statify")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        layout.addWidget(title)

        description = QLabel(
            "Your all-in-one statistical data analysis workspace."
        )
        description.setStyleSheet("color:#64748B; font-size:14px;")
        layout.addWidget(description)

        # Statistics cards
        cards_layout = QHBoxLayout()

        self.rows_label = QLabel("0")
        self.columns_label = QLabel("0")
        self.missing_label = QLabel("0")

        cards = [
            ("Total Rows", self.rows_label),
            ("Total Columns", self.columns_label),
            ("Missing Values", self.missing_label)
        ]

        card_colors = [
            "#4357FF",
            "#719600",
            "#FF6B6B"
         ]

        for i, (name, value) in enumerate(cards):

            card = QFrame()
            card.setObjectName("Card")
            card.setMinimumHeight(115)

            card.setStyleSheet("""
                QFrame#Card {
                    background-color: #FFFFFF;
                    border: 1px solid #E9E2D8;
                    border-radius: 16px;
                }
            """)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(22, 18, 22, 18)
            card_layout.setSpacing(12)

            label = QLabel(name)
            label.setStyleSheet("""
                color: #5B5365;
                font-size: 14px;
                font-weight: 600;
                border: none;
            """)

            value.setStyleSheet(f"""
                color: {card_colors[i]};
                font-size: 32px;
                font-weight: bold;
                border: none;
            """)

            card_layout.addWidget(label)
            card_layout.addWidget(value)

            cards_layout.addWidget(card)

        layout.addLayout(cards_layout)

        
                # Upload section
        upload_card = QFrame()
        upload_card.setObjectName("Card")

        upload_layout = QVBoxLayout(upload_card)
        upload_layout.setContentsMargins(25, 25, 25, 25)

        upload_title = QLabel("Start your analysis")
        upload_title.setFont(QFont("Segoe UI", 17, QFont.Bold))

        upload_text = QLabel(
            "Upload your dataset to explore and analyze your data."
        )
        upload_text.setStyleSheet("color:#64748B;")

        upload_button = QPushButton("  +  Upload Dataset")
        upload_button.setObjectName("Primary")
        upload_button.clicked.connect(self.upload_file)

        upload_layout.addWidget(upload_title)
        upload_layout.addWidget(upload_text)
        upload_layout.addSpacing(10)
        upload_layout.addWidget(upload_button)

        layout.addWidget(upload_card)
    
        # Dashboard Charts

        charts_layout = QHBoxLayout()

        # Dataset Distribution Chart
        distribution_card = QFrame()
        distribution_card.setObjectName("Card")
        distribution_layout = QVBoxLayout(distribution_card)

        distribution_layout.addWidget(
            QLabel("Dataset Distribution")
        )

        self.dashboard_figure = Figure(figsize=(5, 3))
        self.dashboard_canvas = FigureCanvas(
            self.dashboard_figure
        )

        distribution_layout.addWidget(self.dashboard_canvas)

        # Missing Values Chart
        missing_card = QFrame()
        missing_card.setObjectName("Card")
        missing_layout = QVBoxLayout(missing_card)

        missing_layout.addWidget(
            QLabel("Missing Values Overview")
        )

        self.missing_figure = Figure(figsize=(5, 3))
        self.missing_canvas = FigureCanvas(
            self.missing_figure
        )

        missing_layout.addWidget(self.missing_canvas)

        charts_layout.addWidget(distribution_card)
        charts_layout.addWidget(missing_card)

        layout.addLayout(charts_layout)


        # Recent Activity Section
        activity_card = QFrame()
        activity_card.setObjectName("Card")
        activity_card.setStyleSheet("""
            QFrame#Card {
                background-color: #F0EBFF;
                border: 1px solid #D8CCFF;
                border-radius: 15px;
            }
        """)

        activity_layout = QVBoxLayout(activity_card)
        activity_layout.setContentsMargins(22, 18, 22, 18)

        activity_title = QLabel("Recent Activity")
        activity_title.setFont(
            QFont("Segoe UI", 16, QFont.Bold)
        )

        self.activity_label = QLabel(
            "No recent activity yet."
        )
        self.activity_label.setStyleSheet(
            "color: #51436B; font-size: 13px;"
        )

        activity_layout.addWidget(activity_title)
        activity_layout.addWidget(self.activity_label)

        layout.addWidget(activity_card)

        layout.addStretch()

        return page

   
   
   
    def create_data_page(self):

        page = QWidget()
        main_layout = QVBoxLayout(page)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Main Page Scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(18)

        # Page Title
        title = QLabel("Data Management")
        title.setFont(QFont("Segoe UI", 23, QFont.Bold))
        title.setStyleSheet("color: #1E293B;")
        layout.addWidget(title)

        subtitle = QLabel(
            "Upload, clean, explore and manage your dataset."
        )
        subtitle.setStyleSheet("color: #64748B; font-size: 13px;")
        layout.addWidget(subtitle)

        # Upload Card
        upload_card = QFrame()
        upload_card.setObjectName("Card")
        upload_layout = QVBoxLayout(upload_card)
        upload_layout.setContentsMargins(22, 18, 22, 18)
        upload_layout.setSpacing(10)

        upload_title = QLabel("Dataset Upload")
        upload_title.setFont(QFont("Segoe UI", 16, QFont.Bold))

        upload_button = QPushButton("Upload Dataset")
        upload_button.setObjectName("Primary")
        upload_button.setFixedHeight(42)
        upload_button.clicked.connect(self.upload_file)

        self.file_label = QLabel("No dataset uploaded")
        self.file_label.setStyleSheet(
            "color: #64748B; font-size: 13px;"
        )

        upload_layout.addWidget(upload_title)
        upload_layout.addWidget(upload_button)
        upload_layout.addWidget(self.file_label)

        layout.addWidget(upload_card)

        # Data Cleaning Card
        cleaning_card = QFrame()
        cleaning_card.setObjectName("Card")
        cleaning_layout = QVBoxLayout(cleaning_card)
        cleaning_layout.setContentsMargins(22, 18, 22, 18)
        cleaning_layout.setSpacing(14)

        cleaning_title = QLabel("Data Cleaning & Analysis")
        cleaning_title.setFont(QFont("Segoe UI", 16, QFont.Bold))

        cleaning_buttons = QGridLayout()
        cleaning_buttons.setSpacing(10)

        missing_button = QPushButton("Detect Missing Values")
        missing_button.clicked.connect(self.detect_missing_values)

        duplicates_button = QPushButton("Remove Duplicates")
        duplicates_button.clicked.connect(self.remove_duplicates)

        outlier_button = QPushButton("Detect Outliers")
        outlier_button.clicked.connect(self.detect_outliers)

        missing_handle_button = QPushButton("Handle Missing Values")
        missing_handle_button.clicked.connect(self.handle_missing_values)

        stats_button = QPushButton("Descriptive Statistics")
        stats_button.setObjectName("Primary")
        stats_button.clicked.connect(self.show_statistics)

        export_button = QPushButton("Export to Excel")
        export_button.clicked.connect(self.export_excel)

        pdf_button = QPushButton("Export to PDF")
        pdf_button.clicked.connect(self.export_pdf)

        buttons = [
            missing_button,
            duplicates_button,
            outlier_button,
            missing_handle_button,
            stats_button,
            export_button,
            pdf_button
        ]


        for index, button in enumerate(buttons):
            button.setMinimumHeight(45)

            if button != stats_button:
                button.setStyleSheet("""
                    QPushButton {
                        background-color: #EAE4F6;
                        color: #51436F;
                        border: 1px solid #D9CEED;
                        border-radius: 9px;
                        padding: 10px;
                        font-size: 12px;
                        font-weight: bold;
                    }

                    QPushButton:hover {
                        background-color: #D9D0F2;
                        color: #302B40;
                        border: 1px solid #B9A7DC;
                    }
                """)

            cleaning_buttons.addWidget(
                button, index // 2, index % 2
            )


        cleaning_layout.addWidget(cleaning_title)
        cleaning_layout.addLayout(cleaning_buttons)

        layout.addWidget(cleaning_card)

        # Dataset Preview Card
        preview_card = QFrame()
        preview_card.setObjectName("Card")
        preview_layout = QVBoxLayout(preview_card)
        preview_layout.setContentsMargins(18, 16, 18, 16)
        preview_layout.setSpacing(12)

        preview_title = QLabel("Dataset Preview")
        preview_title.setFont(QFont("Segoe UI", 16, QFont.Bold))

        self.table = QTableWidget()
        self.table.setMinimumHeight(150)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        preview_layout.addWidget(preview_title)
        preview_layout.addWidget(self.table)

        layout.addWidget(preview_card)
        layout.addStretch()

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        return page

    def create_test_page(self):

        page = QWidget()

        main_layout = QVBoxLayout(page)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        title = QLabel("Hypothesis Testing")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #1E293B;")
        layout.addWidget(title)

        description = QLabel(
            "Perform statistical tests and evaluate your hypotheses."
        )
        description.setStyleSheet(
            "color: #71677E; font-size: 14px;"
        )
        layout.addWidget(description)

        # One Sample T-Test Card
        card = QFrame()
        card.setObjectName("Card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 22, 24, 22)
        card_layout.setSpacing(14)

        test_title = QLabel("One Sample T-Test")
        test_title.setFont(QFont("Segoe UI", 17, QFont.Bold))
        card_layout.addWidget(test_title)

        card_layout.addWidget(QLabel("Select Numeric Column"))

        self.test_column = QComboBox()
        card_layout.addWidget(self.test_column)

        card_layout.addWidget(
            QLabel("Hypothesized Mean (Test Value)")
        )

        self.test_value = QLineEdit()
        self.test_value.setPlaceholderText("Example: 70")
        card_layout.addWidget(self.test_value)

        run_button = QPushButton("Run T-Test")
        run_button.setObjectName("Primary")
        run_button.setMinimumHeight(42)
        run_button.clicked.connect(self.run_one_sample_test)
        card_layout.addWidget(run_button)

        self.test_result = QLabel(
            "Your test results will appear here."
        )
        self.test_result.setWordWrap(True)
        self.test_result.setMinimumHeight(55)
        self.test_result.setStyleSheet("""
            background-color: #EFF6FF;
            padding: 16px;
            border-radius: 8px;
            color: #263449;
            font-size: 13px;
        """)
        card_layout.addWidget(self.test_result)

        layout.addWidget(card)

        # Independent Samples T-Test Card
        second_card = QFrame()
        second_card.setObjectName("Card")

        second_layout = QVBoxLayout(second_card)
        second_layout.setContentsMargins(24, 22, 24, 22)
        second_layout.setSpacing(14)

        second_title = QLabel("Independent Samples T-Test")
        second_title.setFont(QFont("Segoe UI", 17, QFont.Bold))
        second_layout.addWidget(second_title)

        second_layout.addWidget(QLabel("Select Numeric Column"))

        self.ind_numeric = QComboBox()
        second_layout.addWidget(self.ind_numeric)

        second_layout.addWidget(QLabel("Select Group Column"))

        self.ind_group = QComboBox()
        second_layout.addWidget(self.ind_group)

        second_button = QPushButton("Run Independent T-Test")
        second_button.setObjectName("Primary")
        second_button.setMinimumHeight(42)
        second_button.clicked.connect(self.run_independent_test)
        second_layout.addWidget(second_button)

        self.ind_result = QLabel(
            "Independent test results will appear here."
        )
        self.ind_result.setWordWrap(True)
        self.ind_result.setMinimumHeight(55)
        self.ind_result.setStyleSheet("""
            background-color: #EFF6FF;
            padding: 16px;
            border-radius: 8px;
            color: #263449;
            font-size: 13px;
        """)
        second_layout.addWidget(self.ind_result)

        layout.addWidget(second_card)

        # Chi-Square Test Card
        third_card = QFrame()
        third_card.setObjectName("Card")

        third_layout = QVBoxLayout(third_card)
        third_layout.setContentsMargins(24, 22, 24, 22)
        third_layout.setSpacing(14)

        third_title = QLabel("Chi-Square Test")
        third_title.setFont(QFont("Segoe UI", 17, QFont.Bold))
        third_layout.addWidget(third_title)

        third_layout.addWidget(
            QLabel("Select First Categorical Column")
        )

        self.chi_column1 = QComboBox()
        third_layout.addWidget(self.chi_column1)

        third_layout.addWidget(
            QLabel("Select Second Categorical Column")
        )

        self.chi_column2 = QComboBox()
        third_layout.addWidget(self.chi_column2)

        chi_button = QPushButton("Run Chi-Square Test")
        chi_button.setObjectName("Primary")
        chi_button.setMinimumHeight(42)
        chi_button.clicked.connect(self.run_chi_square)
        third_layout.addWidget(chi_button)

        self.chi_result = QLabel(
            "Chi-Square results will appear here."
        )
        self.chi_result.setWordWrap(True)
        self.chi_result.setMinimumHeight(55)
        self.chi_result.setStyleSheet("""
            background-color: #EFF6FF;
            padding: 16px;
            border-radius: 8px;
            color: #263449;
            font-size: 13px;
        """)
        third_layout.addWidget(self.chi_result)

        layout.addWidget(third_card)
        layout.addStretch()

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        return page


    
    def create_correlation_page(self):

        page = QWidget()

        main_layout = QVBoxLayout(page)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        # Page Title
        title = QLabel("Correlation & Regression")
        title.setFont(QFont("Segoe UI", 23, QFont.Bold))
        title.setStyleSheet("color: #1E293B;")
        layout.addWidget(title)

        description = QLabel(
            "Analyze relationships between numerical variables."
        )
        description.setStyleSheet(
            "color: #64748B; font-size: 13px;"
        )
        layout.addWidget(description)

        # Analysis Card
        card = QFrame()
        card.setObjectName("Card")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 22, 24, 22)
        card_layout.setSpacing(14)

        card_title = QLabel("Correlation Analysis")
        card_title.setFont(QFont("Segoe UI", 17, QFont.Bold))
        card_layout.addWidget(card_title)

        card_layout.addWidget(
            QLabel("Select First Numeric Column")
        )

        self.corr_column1 = QComboBox()
        card_layout.addWidget(self.corr_column1)

        card_layout.addWidget(
            QLabel("Select Second Numeric Column")
        )

        self.corr_column2 = QComboBox()
        card_layout.addWidget(self.corr_column2)

        corr_button = QPushButton("Calculate Correlation")
        corr_button.setObjectName("Primary")
        corr_button.setMinimumHeight(42)
        corr_button.clicked.connect(self.calculate_correlation)
        card_layout.addWidget(corr_button)

        # Results
        result_title = QLabel("Analysis Results")
        result_title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        card_layout.addWidget(result_title)

        self.corr_result = QLabel(
            "Correlation results will appear here."
        )
        self.corr_result.setWordWrap(True)
        self.corr_result.setMinimumHeight(55)
        self.corr_result.setStyleSheet("""
            background-color: #EFF6FF;
            padding: 16px;
            border-radius: 8px;
            color: #263449;
            font-size: 13px;
        """)
        card_layout.addWidget(self.corr_result)

        layout.addWidget(card)

        # Graph Card
        graph_card = QFrame()
        graph_card.setObjectName("Card")

        graph_layout = QVBoxLayout(graph_card)
        graph_layout.setContentsMargins(22, 20, 22, 20)
        graph_layout.setSpacing(12)

        graph_title = QLabel("Correlation Visualization")
        graph_title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        graph_layout.addWidget(graph_title)

        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(350)

        graph_layout.addWidget(self.canvas)

        layout.addWidget(graph_card)
        layout.addStretch()

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        return page

    
    def run_one_sample_test(self):

        if self.df is None:
            QMessageBox.warning(
                self, "No Dataset",
                "Please upload a dataset first."
            )
            return

        column = self.test_column.currentText()

        if not column:
            QMessageBox.warning(
                self, "No Column",
                "Please select a numeric column."
            )
            return

        try:
            test_value = float(self.test_value.text())

            data = pd.to_numeric(
                self.df[column], errors="coerce"
            ).dropna()

            if len(data) < 2:
                QMessageBox.warning(
                    self, "Insufficient Data",
                    "At least two numeric values are required."
                )
                return

            if data.nunique() < 2:
                QMessageBox.warning(
                    self, "Invalid Data",
                    "The selected column must contain variation."
                )
                return

            result = stats.ttest_1samp(
                data, popmean=test_value
            )

            p_value = result.pvalue
            t_statistic = result.statistic

            if p_value < 0.05:
                conclusion = (
                    "Reject the Null Hypothesis (H0). "
                    "The sample mean is significantly different "
                    "from the hypothesized mean."
                )
            else:
                conclusion = (
                    "Fail to reject the Null Hypothesis (H0). "
                    "There is not enough evidence that the "
                    "sample mean is different."
                )
            self.test_results["One Sample T-Test"] = (
              f"Column: {column}\n"
              f"Sample Size: {len(data)}\n"
              f"Mean: {data.mean():.2f}\n"
              f"Test Value: {test_value}\n"
              f"T-Statistic: {t_statistic:.4f}\n"
              f"P-Value: {p_value:.4f}\n"
              f"Conclusion: {conclusion}"
                )
            self.test_result.setText(
                f"Test: One Sample T-Test\n\n"
                f"Column: {column}\n"
                f"Sample Size: {len(data)}\n"
                f"Sample Mean: {data.mean():.4f}\n"
                f"Test Value: {test_value:.4f}\n"
                f"T-Statistic: {t_statistic:.4f}\n"
                f"P-Value: {p_value:.6f}\n"
                f"Significance Level: 0.05\n\n"
                f"Conclusion:\n{conclusion}"
            )

        except ValueError:
            QMessageBox.warning(
                self, "Invalid Value",
                "Please enter a valid numeric test value."
            )

        except Exception as error:
            QMessageBox.critical(
                self, "Test Error", str(error)
            )

    def calculate_correlation(self):

        if self.df is None:
            QMessageBox.warning(
                self,
                "No Dataset",
                "Please upload a dataset first."
            )
            return

        column1 = self.corr_column1.currentText()
        column2 = self.corr_column2.currentText()

        if not column1 or not column2:
            QMessageBox.warning(
                self,
                "Missing Columns",
                "Please select two numeric columns."
            )
            return

        if column1 == column2:
            QMessageBox.warning(
                self,
                "Invalid Selection",
                "Please select two different columns."
            )
            return

        correlation = self.df[column1].corr(
            self.df[column2],
            method="pearson"
        )

        if pd.isna(correlation):
            QMessageBox.warning(
                self,
                "Calculation Error",
                "Correlation cannot be calculated for these columns."
            )
            return

        if correlation > 0:
            interpretation = "Positive Correlation"
        elif correlation < 0:
            interpretation = "Negative Correlation"
        else:
            interpretation = "No Linear Correlation"

        self.correlation_result_text = (
            f"Column 1: {column1}\n"
            f"Column 2: {column2}\n"
            f"Pearson Correlation: {correlation:.4f}\n"
            f"Interpretation: {interpretation}"
        )

        self.corr_result.setText(
            f"Pearson Correlation: {correlation:.4f}\n"
            f"Interpretation: {interpretation}"
        )
        # Draw Scatter Plot
        self.figure.clear()

        ax = self.figure.add_subplot(111)

        x = self.df[column1]
        y = self.df[column2]

        ax.scatter(x, y, label="Data Points")

        # Add Trendline
        slope, intercept = np.polyfit(x, y, 1)

        ax.plot(
         x,
        slope * x + intercept,
        color="red",
        label="Trendline"
        )

        ax.set_xlabel(column1)
        ax.set_ylabel(column2)
        ax.set_title("Correlation Scatter Plot")
        ax.legend()
        ax.grid(True)

        self.figure.tight_layout()
        self.canvas.draw()

        
        self.add_activity("Correlation Analysis performed")

    def run_independent_test(self):

        if self.df is None:
            QMessageBox.warning(
                self, "No Dataset",
                "Please upload a dataset first."
            )
            return

        numeric_column = self.ind_numeric.currentText()
        group_column = self.ind_group.currentText()

        if not numeric_column or not group_column:
            QMessageBox.warning(
                self, "Missing Selection",
                "Please select both columns."
            )
            return

        if numeric_column == group_column:
            QMessageBox.warning(
                self, "Invalid Selection",
                "Choose different numeric and group columns."
            )
            return

        try:
            clean_data = self.df[
                [numeric_column, group_column]
            ].copy()

            clean_data[numeric_column] = pd.to_numeric(
                clean_data[numeric_column],
                errors="coerce"
            )

            clean_data = clean_data.dropna()

            groups = clean_data[group_column].unique()

            if len(groups) != 2:
                QMessageBox.warning(
                    self, "Invalid Groups",
                    "The group column must contain exactly two groups."
                )
                return

            group1 = clean_data[
                clean_data[group_column] == groups[0]
            ][numeric_column]

            group2 = clean_data[
                clean_data[group_column] == groups[1]
            ][numeric_column]

            if len(group1) < 2 or len(group2) < 2:
                QMessageBox.warning(
                    self, "Insufficient Data",
                    "Each group needs at least two numeric values."
                )
                return

            result = stats.ttest_ind(
                group1, group2, equal_var=False
            )

            p_value = result.pvalue
            t_statistic = result.statistic

            if p_value < 0.05:
                conclusion = (
                    "Reject H0. There is a statistically "
                    "significant difference between the groups."
                )
            else:
                conclusion = (
                    "Fail to reject H0. There is not enough "
                    "evidence of a significant difference."
                )

            self.test_results["Independent Samples T-Test"] = (
                 f"Grouping Column: {group_column}\n"
                 f"Group 1: {groups[0]}\n"
                 f"Group 1 Size: {len(group1)}\n"
                 f"Group 1 Mean: {group1.mean():.2f}\n"
                 f"Group 2: {groups[1]}\n"
                 f"Group 2 Size: {len(group2)}\n"
                 f"Group 2 Mean: {group2.mean():.2f}\n"
                 f"T-Statistic: {t_statistic:.4f}\n"
                 f"P-Value: {p_value:.4f}\n"
                 f"Conclusion: {conclusion}"
                 )

            self.ind_result.setText(
                f"Test: Independent Samples T-Test\n\n"
                f"Numeric Column: {numeric_column}\n"
                f"Group Column: {group_column}\n\n"
                f"Group 1: {groups[0]} "
                f"(n={len(group1)}, mean={group1.mean():.2f})\n"
                f"Group 2: {groups[1]} "
                f"(n={len(group2)}, mean={group2.mean():.2f})\n\n"
                f"T-Statistic: {t_statistic:.4f}\n"
                f"P-Value: {p_value:.6f}\n"
                f"Significance Level: 0.05\n\n"
                f"Conclusion:\n{conclusion}"
            )
            
            self.add_activity("Independent Samples T-Test performed")
        except Exception as error:
            QMessageBox.critical(
                self, "Test Error", str(error)
            )
    def run_chi_square(self):

        if self.df is None:
            QMessageBox.warning(
                self,
                "No Dataset",
                "Please upload a dataset first."
            )
            return

        column1 = self.chi_column1.currentText()
        column2 = self.chi_column2.currentText()

        if not column1 or not column2:
            QMessageBox.warning(
                self,
                "Missing Columns",
                "Please select two columns."
            )
            return

        if column1 == column2:
            QMessageBox.warning(
                self,
                "Invalid Selection",
                "Please select two different columns."
            )
            return

        contingency_table = pd.crosstab(
            self.df[column1],
            self.df[column2]
        )

        if contingency_table.shape[0] < 2 or contingency_table.shape[1] < 2:
            QMessageBox.warning(
                self,
                "Invalid Data",
                "Each column must have at least two categories."
            )
            return

        chi2, p_value, dof, expected = stats.chi2_contingency(
            contingency_table
        )

        if p_value < 0.05:
            conclusion = "Reject H0: There is a significant relationship."
        else:
            conclusion = "Fail to reject H0: No significant relationship was found."

        self.chi_result.setText(
            f"Chi-Square Statistic: {chi2:.4f}\n"
            f"P-Value: {p_value:.6f}\n"
            f"Degrees of Freedom: {dof}\n"
            f"Significance Level: 0.05\n\n"
            f"Conclusion: {conclusion}"
        )
        self.add_activity("Chi-Square Test performed")
    def show_section(self, name):

        if name == "Dashboard":
            self.stack.setCurrentWidget(self.dashboard)

        elif name == "Data Management":
            self.stack.setCurrentWidget(self.data_page)

        elif name == "Descriptive Statistics":
            self.show_statistics()

        
        elif name == "Hypothesis Testing":

            if self.df is None:
                QMessageBox.warning(
                    self,
                    "No Dataset",
                    "Please upload a dataset first."
                )
                return

            numeric_columns = self.df.select_dtypes(
                include=np.number
            ).columns.tolist()

            categorical_columns = self.df.select_dtypes(
                exclude=np.number
            ).columns.tolist()

            # One Sample T-Test
            self.test_column.clear()
            self.test_column.addItems(numeric_columns)

            # Independent Samples T-Test
            self.ind_numeric.clear()
            self.ind_numeric.addItems(numeric_columns)

            self.ind_group.clear()
            self.ind_group.addItems(categorical_columns)
            
                        # Chi-Square Test
            self.chi_column1.clear()
            self.chi_column1.addItems(categorical_columns)

            self.chi_column2.clear()
            self.chi_column2.addItems(categorical_columns)

            self.stack.setCurrentWidget(self.test_page)

       
        elif name == "Correlation & Regression":

            if self.df is None:
                QMessageBox.warning(
                    self,
                    "No Dataset",
                    "Please upload a dataset first."
                )
                return

            numeric_columns = self.df.select_dtypes(
                include=np.number
            ).columns.tolist()

            self.corr_column1.clear()
            self.corr_column1.addItems(numeric_columns)

            self.corr_column2.clear()
            self.corr_column2.addItems(numeric_columns)

            self.stack.setCurrentWidget(self.correlation_page)

       
        elif name == "Data Visualization":

            if self.df is None:
                QMessageBox.warning(
                    self,
                    "No Dataset",
                    "Please upload a dataset first."
                )
                return

            self.chart_column.clear()
            columns = self.df.columns.tolist()
            self.chart_column.addItems(columns)

            self.stack.setCurrentWidget(self.visualization_page)

        elif name == "Export Reports":

            self.stack.setCurrentWidget(self.export_page)


        elif name == "About Statify":

            self.stack.setCurrentWidget(self.about_page)    

        else:
            QMessageBox.information(
                self,
                "Coming Soon",
                name + " will be available in the next development stage."
            )
   
    
    def upload_file(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Choose Dataset",
            "",
            "Data Files (*.csv *.xlsx *.xls)"
        )

        if not path:
            return

        try:
            if path.lower().endswith(".csv"):
                self.df = pd.read_csv(
                    path,
                    sep=",",
                    engine="python",
                    encoding="utf-8-sig"
                )
            else:
                self.df = pd.read_excel(path)

            print("File path:", path)
            print("Number of rows:", len(self.df))
            print("Columns:", self.df.columns.tolist())
            print(self.df.tail())

            self.update_dashboard()

            self.file_label.setText(
              f"Uploaded File: {os.path.basename(path)}"
               )

            self.display_data()
            self.add_activity("Dataset uploaded successfully")
            self.stack.setCurrentWidget(self.data_page)

        except Exception as error:
            QMessageBox.critical(
                self, "Upload Error", str(error)
            )


    def update_dashboard(self):

        self.rows_label.setText(str(self.df.shape[0]))
        self.columns_label.setText(str(self.df.shape[1]))
        self.missing_label.setText(str(self.df.isnull().sum().sum()))

        self.update_dashboard_charts()

    
    
    def display_data(self):

        if self.df is None:
            return

        preview = self.df

        self.table.setRowCount(len(preview))
        self.table.setColumnCount(len(preview.columns))

        self.table.setHorizontalHeaderLabels(
            [str(col) for col in preview.columns]
        )

        for row in range(len(preview)):
            for col in range(len(preview.columns)):

                value = preview.iloc[row, col]

                item = QTableWidgetItem(str(value))
                item.setFlags(
                    item.flags() & ~Qt.ItemFlag.ItemIsEditable
                )

                self.table.setItem(row, col, item)

        # Adjust table height based on number of rows
        header_height = self.table.horizontalHeader().height()
        row_height = self.table.verticalHeader().defaultSectionSize()

        total_height = (
            header_height +
            (len(preview) * row_height) + 8
        )

        if len(preview) <= 10:
            self.table.setMaximumHeight(total_height)
            self.table.setVerticalScrollBarPolicy(
                Qt.ScrollBarAlwaysOff
            )
        else:
            self.table.setMaximumHeight(350)
            self.table.setVerticalScrollBarPolicy(
                Qt.ScrollBarAsNeeded
            )


    def show_statistics(self):

        if self.df is None:
            QMessageBox.warning(
                self, "No Dataset",
                "Please upload a dataset first."
            )
            return

        stats = self.df.describe(include="all").fillna("-")

        dialog = QMainWindow(self)
        dialog.setWindowTitle("Descriptive Statistics")
        dialog.resize(1000, 600)

        table = QTableWidget()
        table.setRowCount(len(stats))
        table.setColumnCount(len(stats.columns))
        table.setVerticalHeaderLabels(
            [str(index) for index in stats.index]
        )
        table.setHorizontalHeaderLabels(
            [str(col) for col in stats.columns]
        )

        for r in range(len(stats)):
            for c in range(len(stats.columns)):
                table.setItem(
                    r, c,
                    QTableWidgetItem(str(stats.iloc[r, c]))
                )

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        dialog.setCentralWidget(table)
        dialog.show()
        self.stats_window = dialog

    def export_excel(self):

        if self.df is None:
            QMessageBox.warning(
                self, "No Dataset",
                "Upload a dataset first."
            )
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Results",
            "Statify_Results.xlsx",
            "Excel Files (*.xlsx)"
        )

        if not path:
            return

        try:
            with pd.ExcelWriter(path) as writer:
                self.df.to_excel(
                    writer, sheet_name="Data", index=False
                )

                self.df.describe(
                    include="all"
                ).to_excel(
                    writer, sheet_name="Statistics"
                )

            self.add_activity("Excel report exported")
            QMessageBox.information(
                self, "Success",
                "Your Excel report was exported successfully!"
            )

        except Exception as error:
            QMessageBox.critical(
                self, "Export Error", str(error)
            )
    
    def detect_missing_values(self):

        if self.df is None:
            QMessageBox.warning(
                self,
                "No Dataset",
                "Please upload a dataset first."
            )
            return

        missing = self.df.isnull().sum()

        report = "Missing Values Report:\n\n"

        for column, count in missing.items():
            report += f"{column}: {count}\n"

        report += f"\nTotal Missing Values: {missing.sum()}"

        QMessageBox.information(
            self,
            "Missing Values",
            report
        )
    
    def remove_duplicates(self):

        if self.df is None:
            QMessageBox.warning(
                self,
                "No Dataset",
                "Please upload a dataset first."
            )
            return

        before = len(self.df)

        self.df = self.df.drop_duplicates().reset_index(drop=True)

        removed = before - len(self.df)

        self.update_dashboard()
        self.display_data()

        QMessageBox.information(
            self,
            "Duplicates Removed",
            f"Duplicate rows removed: {removed}\n"
            f"Remaining rows: {len(self.df)}"
        )
    def handle_missing_values(self):

        if self.df is None:
            QMessageBox.warning(
                self,
                "No Dataset",
                "Please upload a dataset first."
            )
            return

        from PySide6.QtWidgets import QMessageBox

        reply = QMessageBox.question(
            self,
            "Handle Missing Values",
            "Choose Yes to fill missing numeric values with the mean.\n"
            "Choose No to remove rows containing missing values.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:

            numeric_columns = self.df.select_dtypes(
                include=np.number
            ).columns

            for column in numeric_columns:
                self.df[column] = self.df[column].fillna(
                    self.df[column].mean()
                )

            message = "Missing numeric values filled with the mean."

        else:

            self.df = self.df.dropna().reset_index(drop=True)

            message = "Rows containing missing values were removed."

        self.update_dashboard()
        self.display_data()

        QMessageBox.information(
            self,
            "Done",
            message
        )
    
  
    
   
    def detect_outliers(self):

        if self.df is None:
            QMessageBox.warning(
                self,
                "No Dataset",
                "Please upload a dataset first."
            )
            return

        numeric_columns = self.df.select_dtypes(
            include=np.number
        ).columns

        if len(numeric_columns) == 0:
            QMessageBox.information(
                self,
                "Outliers",
                "No numeric columns found."
            )
            return

        outlier_indices = set()
        results = []

        for column in numeric_columns:

            data = self.df[column].dropna()

            if data.empty:
                continue

            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)

            IQR = Q3 - Q1

            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR

            mask = (
                (self.df[column] < lower_bound) |
                (self.df[column] > upper_bound)
            )

            outliers = self.df.loc[mask, column]

            outlier_indices.update(self.df.index[mask])

            if len(outliers) > 0:
                results.append(
                    f"{column}: {len(outliers)} outliers\n"
                    f"Values: {outliers.tolist()}"
                )
            else:
                results.append(
                    f"{column}: No outliers found."
                )

        if not results:
            QMessageBox.information(
                self,
                "Outliers",
                "No valid numeric data found."
            )
            return

        result_text = "\n\n".join(results)

        if not outlier_indices:
            QMessageBox.information(
                self,
                "Outlier Detection Results",
                result_text
            )
            return

        reply = QMessageBox.question(
            self,
            "Outlier Detection Results",
            result_text + "\n\nDo you want to remove these rows?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:

            self.df = self.df.drop(
                index=list(outlier_indices)
            ).reset_index(drop=True)

            self.update_dashboard()
            self.display_data()
            self.add_activity("Outliers removed")

            QMessageBox.information(
                self,
                "Success",
                "Outliers removed successfully!"
            )

    
    def create_visualization_page(self):

        page = QWidget()

        main_layout = QVBoxLayout(page)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        # Page Title
        title = QLabel("Data Visualization")
        title.setFont(QFont("Segoe UI", 23, QFont.Bold))
        title.setStyleSheet("color: #1E293B;")
        layout.addWidget(title)

        description = QLabel(
            "Create different charts to visualize your dataset."
        )
        description.setStyleSheet(
            "color: #64748B; font-size: 13px;"
        )
        layout.addWidget(description)

        # Chart Settings Card
        card = QFrame()
        card.setObjectName("Card")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 22, 24, 22)
        card_layout.setSpacing(14)

        settings_title = QLabel("Chart Settings")
        settings_title.setFont(
            QFont("Segoe UI", 17, QFont.Bold)
        )
        card_layout.addWidget(settings_title)

        card_layout.addWidget(QLabel("Select Chart Type"))

        self.chart_type = QComboBox()
        self.chart_type.addItems([
            "Bar Chart",
            "Histogram",
            "Box Plot",
            "Pie Chart"
        ])
        card_layout.addWidget(self.chart_type)

        card_layout.addWidget(QLabel("Select Column"))

        self.chart_column = QComboBox()
        card_layout.addWidget(self.chart_column)

        chart_button = QPushButton("Generate Chart")
        chart_button.setObjectName("Primary")
        chart_button.setMinimumHeight(42)
        chart_button.clicked.connect(self.generate_chart)

        save_button = QPushButton("Save Chart as PNG")
        save_button.setMinimumHeight(42)
        save_button.clicked.connect(self.save_chart)

        card_layout.addWidget(chart_button)
        card_layout.addWidget(save_button)

        layout.addWidget(card)

        # Chart Display Card
        graph_card = QFrame()
        graph_card.setObjectName("Card")

        graph_layout = QVBoxLayout(graph_card)
        graph_layout.setContentsMargins(22, 20, 22, 20)
        graph_layout.setSpacing(14)

        graph_title = QLabel("Chart Preview")
        graph_title.setFont(
            QFont("Segoe UI", 16, QFont.Bold)
        )
        graph_layout.addWidget(graph_title)

        self.visual_figure = Figure(figsize=(7, 4))
        self.visual_canvas = FigureCanvas(self.visual_figure)
        self.visual_canvas.setMinimumHeight(350)

        graph_layout.addWidget(self.visual_canvas)

        layout.addWidget(graph_card)
        layout.addStretch()

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        return page

    def generate_chart(self):

        if self.df is None:
            return

        chart_type = self.chart_type.currentText()
        column = self.chart_column.currentText()

        if not column:
            QMessageBox.warning(
                self,
                "Missing Column",
                "Please select a column."
            )
            return

        self.visual_figure.clear()
        ax = self.visual_figure.add_subplot(111)

        if chart_type == "Bar Chart":

            counts = self.df[column].value_counts().head(15)

            ax.bar(counts.index.astype(str), counts.values)
            ax.set_xlabel(column)
            ax.set_ylabel("Frequency")
            ax.set_title("Bar Chart")
            ax.tick_params(axis="x", rotation=45)

        elif chart_type == "Histogram":

            if not pd.api.types.is_numeric_dtype(self.df[column]):
                QMessageBox.warning(
                    self,
                    "Invalid Column",
                    "Histogram requires a numeric column."
                )
                return

            ax.hist(self.df[column].dropna(), bins=10)
            ax.set_xlabel(column)
            ax.set_ylabel("Frequency")
            ax.set_title("Histogram")

        elif chart_type == "Box Plot":

            if not pd.api.types.is_numeric_dtype(self.df[column]):
                QMessageBox.warning(
                    self,
                    "Invalid Column",
                    "Box Plot requires a numeric column."
                )
                return

            ax.boxplot(self.df[column].dropna())
            ax.set_ylabel(column)
            ax.set_title("Box Plot")

        elif chart_type == "Pie Chart":

            counts = self.df[column].value_counts().head(10)

            if counts.empty:
                QMessageBox.warning(
                    self,
                    "No Data",
                    "No data available for this chart."
                )
                return

            ax.pie(
                counts.values,
                labels=counts.index.astype(str),
                autopct="%1.1f%%"
            )
            ax.set_title("Pie Chart")

        self.visual_figure.tight_layout()
        self.visual_canvas.draw()
        self.add_activity(f"{chart_type} generated")

    def save_chart(self):

        if self.df is None:
            QMessageBox.warning(
                self,
                "No Dataset",
                "Please upload a dataset first."
            )
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Chart",
            "Statify_Chart.png",
            "PNG Images (*.png)"
        )

        if not path:
            return

        if not path.lower().endswith(".png"):
            path += ".png"

        self.visual_figure.savefig(
            path,
            dpi=300,
            bbox_inches="tight"
        )

        self.add_activity("Chart saved as PNG")

        QMessageBox.information(
            self,
            "Saved Successfully",
            "Chart saved successfully!"
        )
    
    
    
    def update_dashboard_charts(self):

        if self.df is None or self.df.empty:
            return

        # Dataset Distribution
        self.dashboard_figure.clear()
        ax1 = self.dashboard_figure.add_subplot(111)

        numeric_columns = self.df.select_dtypes(
            include=np.number
        ).columns.tolist()

        if numeric_columns:
            column = numeric_columns[0]
            values = self.df[column].dropna()

            if not values.empty:
                ax1.hist(
                    values,
                    bins=10,
                    color="#2563EB",
                    edgecolor="white",
                    linewidth=1.5
                )

                ax1.set_title(
                    f"Distribution of {column}",
                    fontsize=13,
                    fontweight="bold",
                    color="#1E293B"
                )
                ax1.set_xlabel(column, color="#64748B")
                ax1.set_ylabel("Frequency", color="#64748B")
                ax1.grid(axis="y", alpha=0.2)
                ax1.spines["top"].set_visible(False)
                ax1.spines["right"].set_visible(False)

            else:
                ax1.text(
                    0.5, 0.5, "No numeric data",
                    ha="center", va="center"
                )
        else:
            ax1.text(
                0.5, 0.5, "No numeric columns",
                ha="center", va="center"
            )

        self.dashboard_figure.tight_layout()
        self.dashboard_canvas.draw()

        # Missing Values Overview
        self.missing_figure.clear()
        ax2 = self.missing_figure.add_subplot(111)

        missing_counts = self.df.isnull().sum()

        ax2.bar(
            missing_counts.index.astype(str),
            missing_counts.values,
            color="#0D9488",
            edgecolor="white",
            linewidth=1
        )

        ax2.set_title(
            "Missing Values per Column",
            fontsize=13,
            fontweight="bold",
            color="#1E293B"
        )

        ax2.set_ylabel("Missing Count", color="#64748B")
        ax2.tick_params(axis="x", rotation=45)
        ax2.grid(axis="y", alpha=0.2)
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)

        self.missing_figure.tight_layout()
        self.missing_canvas.draw()

    def export_pdf(self):

        if self.df is None:
            QMessageBox.warning(
                self,
                "No Dataset",
                "Please upload a dataset first."
            )
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export PDF Report",
            "Statify_Report.pdf",
            "PDF Files (*.pdf)"
        )

        if not path:
            return

        if not path.lower().endswith(".pdf"):
            path += ".pdf"

        try:
            import io

            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import (
                SimpleDocTemplate,
                Paragraph,
                Spacer,
                Table,
                TableStyle,
                Image as RLImage,
                PageBreak
            )
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import inch

            doc = SimpleDocTemplate(
                path,
                pagesize=A4
            )

            styles = getSampleStyleSheet()
            story = []

            # Report Title
            story.append(
                Paragraph(
                    "Statify - Statistical Report",
                    styles["Title"]
                )
            )

            story.append(Spacer(1, 0.3 * inch))

            # Dataset Overview
            story.append(
                Paragraph(
                    "Dataset Overview",
                    styles["Heading2"]
                )
            )

            overview = [
                ["Metric", "Value"],
                ["Total Rows", str(self.df.shape[0])],
                ["Total Columns", str(self.df.shape[1])],
                [
                    "Missing Values",
                    str(self.df.isnull().sum().sum())
                ],
                [
                    "Duplicate Rows",
                    str(self.df.duplicated().sum())
                ]
            ]

            table = Table(overview)

            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#2563EB")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8)
            ]))

            story.append(table)
            story.append(Spacer(1, 0.3 * inch))

            # Descriptive Statistics
            story.append(
                Paragraph(
                    "Descriptive Statistics",
                    styles["Heading2"]
                )
            )

            statistics = self.df.describe().round(2)

            stats_data = [
                ["Statistic"] + [
                    str(col) for col in statistics.columns
                ]
            ]

            for index, row in statistics.iterrows():
                stats_data.append(
                    [str(index)] + [
                        str(value) for value in row
                    ]
                )

            stats_table = Table(
                stats_data,
                repeatRows=1
            )

            stats_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#2563EB")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 6)
            ]))

            story.append(stats_table)

                      # Hypothesis Testing Results
            story.append(Spacer(1, 0.3 * inch))

            story.append(
                Paragraph(
                    "Hypothesis Testing Results",
                    styles["Heading2"]
                )
            )

            story.append(Spacer(1, 0.2 * inch))

            if self.test_results:

                for test_name, result_text in self.test_results.items():

                    story.append(
                        Paragraph(
                            test_name,
                            styles["Heading3"]
                        )
                    )

                    for line in result_text.split("\n"):
                        story.append(
                            Paragraph(line, styles["Normal"])
                        )

                    story.append(Spacer(1, 0.2 * inch))

            else:
                story.append(
                    Paragraph(
                        "No hypothesis tests have been performed yet.",
                        styles["Normal"]
                    )
                )
            
                        # Correlation & Regression Results
            story.append(Spacer(1, 0.3 * inch))

            story.append(
                Paragraph(
                    "Correlation & Regression Results",
                    styles["Heading2"]
                )
            )

            story.append(Spacer(1, 0.2 * inch))

            if hasattr(self, "correlation_result_text"):

                for line in self.correlation_result_text.split("\n"):
                    story.append(
                        Paragraph(line, styles["Normal"])
                    )

            else:
                story.append(
                    Paragraph(
                        "No correlation analysis has been performed yet.",
                        styles["Normal"]
                    )
                )
            
            # Charts Section
            story.append(PageBreak())

            story.append(
                Paragraph(
                    "Data Visualization",
                    styles["Heading2"]
                )
            )

            story.append(Spacer(1, 0.2 * inch))

            # Dataset Distribution Chart
            numeric_columns = self.df.select_dtypes(
                include=np.number
            ).columns.tolist()

            if numeric_columns:

                column = numeric_columns[0]
                values = self.df[column].dropna()

                if not values.empty:

                    chart_figure = Figure(figsize=(7, 4))
                    ax = chart_figure.add_subplot(111)

                    ax.hist(values, bins=10)
                    ax.set_title(
                        f"Distribution of {column}"
                    )
                    ax.set_xlabel(column)
                    ax.set_ylabel("Frequency")

                    chart_buffer = io.BytesIO()

                    chart_figure.savefig(
                        chart_buffer,
                        format="png",
                        dpi=150,
                        bbox_inches="tight"
                    )

                    chart_buffer.seek(0)

                    story.append(
                        Paragraph(
                            "Dataset Distribution",
                            styles["Heading3"]
                        )
                    )

                    story.append(
                        RLImage(
                            chart_buffer,
                            width=6 * inch,
                            height=3.4 * inch
                        )
                    )

            # Missing Values Chart
            missing_counts = self.df.isnull().sum()

            missing_figure = Figure(figsize=(7, 4))
            ax = missing_figure.add_subplot(111)

            ax.bar(
                missing_counts.index.astype(str),
                missing_counts.values
            )

            ax.set_title("Missing Values per Column")
            ax.set_ylabel("Missing Count")
            ax.tick_params(axis="x", rotation=45)

            missing_figure.tight_layout()

            missing_buffer = io.BytesIO()

            missing_figure.savefig(
                missing_buffer,
                format="png",
                dpi=150,
                bbox_inches="tight"
            )

            missing_buffer.seek(0)

            story.append(Spacer(1, 0.3 * inch))

            story.append(
                Paragraph(
                    "Missing Values Overview",
                    styles["Heading3"]
                )
            )

            story.append(
                RLImage(
                    missing_buffer,
                    width=6 * inch,
                    height=3.4 * inch
                )
            )

            # Build PDF
            doc.build(story)

            self.add_activity("PDF report exported")

            QMessageBox.information(
                self,
                "Success",
                "PDF report exported successfully!"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "PDF Export Error",
                str(error)
            )

    def create_export_page(self):

        page = QWidget()
        main_layout = QVBoxLayout(page)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        title = QLabel("Export Reports")
        title.setFont(QFont("Segoe UI", 23, QFont.Bold))
        layout.addWidget(title)

        description = QLabel(
            "Export your statistical analysis results and reports."
        )
        description.setStyleSheet("color:#64748B;")
        layout.addWidget(description)

        # Export Options Card
        card = QFrame()
        card.setObjectName("Card")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(25, 25, 25, 25)
        card_layout.setSpacing(15)

        card_title = QLabel("Choose Export Format")
        card_title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        card_layout.addWidget(card_title)

        pdf_button = QPushButton("Export Report as PDF")
        pdf_button.setObjectName("Primary")
        pdf_button.setMinimumHeight(45)
        pdf_button.clicked.connect(self.export_pdf)

        excel_button = QPushButton("Export Data as Excel")
        excel_button.setMinimumHeight(45)
        excel_button.clicked.connect(self.export_excel)

        card_layout.addWidget(pdf_button)
        card_layout.addWidget(excel_button)

        layout.addWidget(card)
        layout.addStretch()

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        return page

    
    def create_about_page(self):

        page = QWidget()
        main_layout = QVBoxLayout(page)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(22)

        title = QLabel("About Statify")
        title.setFont(QFont("Segoe UI", 25, QFont.Bold))
        layout.addWidget(title)

        subtitle = QLabel(
            "Learn more about your statistical analysis software."
        )
        subtitle.setStyleSheet("color:#64748B; font-size:13px;")
        layout.addWidget(subtitle)

        card = QFrame()
        card.setObjectName("Card")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(30, 30, 30, 30)
        card_layout.setSpacing(15)

        logo = QLabel("Statify.")
        logo.setFont(QFont("Segoe UI", 32, QFont.Bold))
        logo.setStyleSheet("color:#2563EB;")

        description = QLabel(
            "Statify is a statistical analysis desktop application "
            "designed to help users explore, analyze, and visualize data."
        )
        description.setWordWrap(True)
        description.setStyleSheet(
            "color:#475569; font-size:14px;"
        )

        features_title = QLabel("Main Features")
        features_title.setFont(
            QFont("Segoe UI", 17, QFont.Bold)
        )

        features = QLabel(
            "• Data Management and Cleaning\n"
            "• Descriptive Statistics\n"
            "• Hypothesis Testing\n"
            "• Correlation and Regression\n"
            "• Data Visualization\n"
            "• Export Reports as PDF and Excel"
        )
        features.setStyleSheet(
            "color:#475569; font-size:14px; line-height:25px;"
        )

        version = QLabel("Version 1.0")
        version.setStyleSheet(
            "color:#2563EB; font-size:13px; font-weight:bold;"
        )

        card_layout.addWidget(logo)
        card_layout.addWidget(description)
        card_layout.addSpacing(10)
        card_layout.addWidget(features_title)
        card_layout.addWidget(features)
        card_layout.addSpacing(10)
        card_layout.addWidget(version)

        layout.addWidget(card)
        layout.addStretch()

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        return page
    

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = Statify()
    window.show()

    sys.exit(app.exec())
