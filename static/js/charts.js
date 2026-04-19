/**
 * Chart.js utilities and configurations for UPI Fraud Detection App
 * Handles data visualization across the dashboard and analytics pages
 */

const ChartManager = {
    // Default chart configuration
    defaultConfig: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: true,
                position: 'top',
                labels: {
                    usePointStyle: true,
                    padding: 20,
                    font: {
                        size: 12,
                        weight: '500'
                    }
                }
            },
            tooltip: {
                backgroundColor: 'rgba(0, 0, 0, 0.8)',
                titleColor: '#fff',
                bodyColor: '#fff',
                borderColor: 'rgba(255, 255, 255, 0.1)',
                borderWidth: 1,
                cornerRadius: 8,
                displayColors: true,
                usePointStyle: true
            }
        },
        animation: {
            duration: 1000,
            easing: 'easeInOutQuart'
        }
    },

    // Color schemes
    colors: {
        primary: '#0d6efd',
        success: '#198754',
        warning: '#ffc107',
        danger: '#dc3545',
        info: '#0dcaf0',
        secondary: '#6c757d',
        light: '#f8f9fa',
        dark: '#212529'
    },

    gradients: {},

    // Initialize gradient colors
    initGradients: (ctx) => {
        if (!ctx) return;

        ChartManager.gradients = {
            primary: ChartManager.createGradient(ctx, '#0d6efd', '#6610f2'),
            success: ChartManager.createGradient(ctx, '#198754', '#20c997'),
            warning: ChartManager.createGradient(ctx, '#ffc107', '#fd7e14'),
            danger: ChartManager.createGradient(ctx, '#dc3545', '#e83e8c'),
            info: ChartManager.createGradient(ctx, '#0dcaf0', '#6f42c1')
        };
    },

    // Create gradient
    createGradient: (ctx, color1, color2) => {
        const gradient = ctx.createLinearGradient(0, 0, 0, 400);
        gradient.addColorStop(0, color1);
        gradient.addColorStop(1, color2);
        return gradient;
    },

    // Fraud trend line chart
    createFraudTrendChart: (ctx, data) => {
        ChartManager.initGradients(ctx);

        const config = {
            type: 'line',
            data: {
                labels: data.labels || [],
                datasets: [{
                    label: 'Total Transactions',
                    data: data.totalTransactions || [],
                    borderColor: ChartManager.colors.primary,
                    backgroundColor: ChartManager.gradients.primary,
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: ChartManager.colors.primary,
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 6,
                    pointHoverRadius: 8
                }, {
                    label: 'Fraud Detected',
                    data: data.fraudDetected || [],
                    borderColor: ChartManager.colors.danger,
                    backgroundColor: ChartManager.gradients.danger,
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: ChartManager.colors.danger,
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 6,
                    pointHoverRadius: 8
                }]
            },
            options: {
                ...ChartManager.defaultConfig,
                scales: {
                    x: {
                        display: true,
                        title: {
                            display: true,
                            text: 'Time Period',
                            font: {
                                size: 14,
                                weight: '600'
                            }
                        },
                        grid: {
                            display: true,
                            color: 'rgba(0, 0, 0, 0.1)'
                        }
                    },
                    y: {
                        display: true,
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Number of Transactions',
                            font: {
                                size: 14,
                                weight: '600'
                            }
                        },
                        grid: {
                            display: true,
                            color: 'rgba(0, 0, 0, 0.1)'
                        },
                        ticks: {
                            callback: function(value) {
                                return value.toLocaleString();
                            }
                        }
                    }
                },
                plugins: {
                    ...ChartManager.defaultConfig.plugins,
                    title: {
                        display: true,
                        text: 'Fraud Detection Trends',
                        font: {
                            size: 16,
                            weight: '700'
                        },
                        padding: 20
                    }
                }
            }
        };

        return new Chart(ctx, config);
    },

    // Detection methods pie chart
    createDetectionMethodChart: (ctx, data) => {
        const config = {
            type: 'doughnut',
            data: {
                labels: data.labels || ['UPI Validation', 'Screenshot Analysis', 'ML Detection'],
                datasets: [{
                    data: data.values || [0, 0, 0],
                    backgroundColor: [
                        ChartManager.colors.success,
                        ChartManager.colors.warning,
                        ChartManager.colors.info
                    ],
                    borderColor: [
                        ChartManager.colors.success,
                        ChartManager.colors.warning,
                        ChartManager.colors.info
                    ],
                    borderWidth: 2,
                    hoverBorderWidth: 4,
                    hoverOffset: 10
                }]
            },
            options: {
                ...ChartManager.defaultConfig,
                cutout: '60%',
                plugins: {
                    ...ChartManager.defaultConfig.plugins,
                    title: {
                        display: true,
                        text: 'Detection Methods Distribution',
                        font: {
                            size: 16,
                            weight: '700'
                        },
                        padding: 20
                    },
                    tooltip: {
                        ...ChartManager.defaultConfig.plugins.tooltip,
                        callbacks: {
                            label: function(context) {
                                const label = context.label || '';
                                const value = context.parsed;
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = total > 0 ? Math.round((value / total) * 100) : 0;
                                return `${label}: ${value} (${percentage}%)`;
                            }
                        }
                    }
                }
            }
        };

        return new Chart(ctx, config);
    },

    // Fraud score distribution histogram
    createFraudScoreChart: (ctx, data) => {
        const config = {
            type: 'bar',
            data: {
                labels: ['0-0.2', '0.2-0.4', '0.4-0.6', '0.6-0.8', '0.8-1.0'],
                datasets: [{
                    label: 'Number of Transactions',
                    data: data.distribution || [0, 0, 0, 0, 0],
                    backgroundColor: [
                        ChartManager.colors.success,
                        ChartManager.colors.info,
                        ChartManager.colors.warning,
                        'orange',
                        ChartManager.colors.danger
                    ],
                    borderColor: [
                        ChartManager.colors.success,
                        ChartManager.colors.info,
                        ChartManager.colors.warning,
                        'orange',
                        ChartManager.colors.danger
                    ],
                    borderWidth: 2,
                    borderRadius: 6,
                    borderSkipped: false
                }]
            },
            options: {
                ...ChartManager.defaultConfig,
                scales: {
                    x: {
                        display: true,
                        title: {
                            display: true,
                            text: 'Fraud Score Range',
                            font: {
                                size: 14,
                                weight: '600'
                            }
                        }
                    },
                    y: {
                        display: true,
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Count',
                            font: {
                                size: 14,
                                weight: '600'
                            }
                        }
                    }
                },
                plugins: {
                    ...ChartManager.defaultConfig.plugins,
                    title: {
                        display: true,
                        text: 'Fraud Score Distribution',
                        font: {
                            size: 16,
                            weight: '700'
                        },
                        padding: 20
                    },
                    legend: {
                        display: false
                    }
                }
            }
        };

        return new Chart(ctx, config);
    },

    // Real-time monitoring chart
    createRealtimeChart: (ctx) => {
        const config = {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Fraud Attempts',
                    data: [],
                    borderColor: ChartManager.colors.danger,
                    backgroundColor: 'rgba(220, 53, 69, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 3,
                    pointHoverRadius: 5
                }]
            },
            options: {
                ...ChartManager.defaultConfig,
                scales: {
                    x: {
                        type: 'time',
                        time: {
                            unit: 'minute',
                            displayFormats: {
                                minute: 'HH:mm'
                            }
                        },
                        title: {
                            display: true,
                            text: 'Time'
                        }
                    },
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Fraud Attempts'
                        }
                    }
                },
                plugins: {
                    ...ChartManager.defaultConfig.plugins,
                    title: {
                        display: true,
                        text: 'Real-time Fraud Monitoring',
                        font: {
                            size: 16,
                            weight: '700'
                        }
                    }
                },
                animation: {
                    duration: 0 // Disable animation for real-time updates
                }
            }
        };

        return new Chart(ctx, config);
    },

    // Amount distribution chart
    createAmountDistributionChart: (ctx, data) => {
        ChartManager.initGradients(ctx);

        const config = {
            type: 'bar',
            data: {
                labels: data.ranges || ['₹0-1K', '₹1K-5K', '₹5K-10K', '₹10K-25K', '₹25K+'],
                datasets: [{
                    label: 'Legitimate',
                    data: data.legitimate || [],
                    backgroundColor: ChartManager.gradients.success,
                    borderColor: ChartManager.colors.success,
                    borderWidth: 2,
                    borderRadius: 4
                }, {
                    label: 'Fraudulent',
                    data: data.fraudulent || [],
                    backgroundColor: ChartManager.gradients.danger,
                    borderColor: ChartManager.colors.danger,
                    borderWidth: 2,
                    borderRadius: 4
                }]
            },
            options: {
                ...ChartManager.defaultConfig,
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Transaction Amount Range'
                        }
                    },
                    y: {
                        beginAtZero: true,
                        stacked: false,
                        title: {
                            display: true,
                            text: 'Number of Transactions'
                        }
                    }
                },
                plugins: {
                    ...ChartManager.defaultConfig.plugins,
                    title: {
                        display: true,
                        text: 'Transaction Amount Distribution',
                        font: {
                            size: 16,
                            weight: '700'
                        }
                    }
                }
            }
        };

        return new Chart(ctx, config);
    },

    // Update chart data
    updateChart: (chart, newData) => {
        if (!chart || !newData) return;

        chart.data.labels = newData.labels || chart.data.labels;
        
        if (chart.data.datasets) {
            chart.data.datasets.forEach((dataset, index) => {
                if (newData.datasets && newData.datasets[index]) {
                    dataset.data = newData.datasets[index].data || dataset.data;
                }
            });
        }

        chart.update('active');
    },

    // Add real-time data point
    addRealtimeData: (chart, timestamp, value) => {
        if (!chart) return;

        const maxPoints = 20;
        
        chart.data.labels.push(timestamp);
        chart.data.datasets[0].data.push(value);

        // Remove old data points
        if (chart.data.labels.length > maxPoints) {
            chart.data.labels.shift();
            chart.data.datasets[0].data.shift();
        }

        chart.update('none');
    },

    // Resize all charts
    resizeCharts: () => {
        Chart.helpers.each(Chart.instances, (instance) => {
            instance.resize();
        });
    },

    // Destroy chart safely
    destroyChart: (chart) => {
        if (chart && typeof chart.destroy === 'function') {
            chart.destroy();
        }
    },

    // Get chart data from API
    fetchChartData: async (endpoint) => {
        try {
            const response = await fetch(endpoint);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error('Failed to fetch chart data:', error);
            if (window.UPIFraudApp) {
                window.UPIFraudApp.utils.showToast('Failed to load chart data', 'error');
            }
            return null;
        }
    }
};

// Chart.js global configuration
Chart.defaults.font.family = '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif';
Chart.defaults.font.size = 12;
Chart.defaults.color = '#6c757d';
Chart.defaults.borderColor = 'rgba(0, 0, 0, 0.1)';

// Responsive chart handling
window.addEventListener('resize', ChartManager.utils.debounce(() => {
    ChartManager.resizeCharts();
}, 250));

// Export for global use
window.ChartManager = ChartManager;

// Auto-initialize charts on page load
document.addEventListener('DOMContentLoaded', () => {
    // Initialize dashboard charts if elements exist
    const fraudTrendCanvas = document.getElementById('fraudTrendChart');
    const detectionMethodCanvas = document.getElementById('detectionMethodChart');
    
    if (fraudTrendCanvas && detectionMethodCanvas) {
        // Fetch data and initialize charts
        ChartManager.fetchChartData('/api/fraud_stats').then(data => {
            if (data) {
                // Initialize fraud trend chart
                const trendChart = ChartManager.createFraudTrendChart(
                    fraudTrendCanvas.getContext('2d'),
                    {
                        labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                        totalTransactions: data.monthly_trends?.map(m => m.total) || [0, 0, 0, 0, 0, 0],
                        fraudDetected: data.monthly_trends?.map(m => m.fraud) || [0, 0, 0, 0, 0, 0]
                    }
                );

                // Initialize detection method chart
                const methodChart = ChartManager.createDetectionMethodChart(
                    detectionMethodCanvas.getContext('2d'),
                    {
                        labels: ['UPI Validation', 'Screenshot Analysis', 'ML Detection'],
                        values: [
                            data.overview?.fraudulent_upi || 0,
                            data.overview?.fraudulent_screenshots || 0,
                            (data.overview?.fraudulent_transactions || 0) - 
                            (data.overview?.fraudulent_upi || 0) - 
                            (data.overview?.fraudulent_screenshots || 0)
                        ]
                    }
                );

                // Store chart instances for later use
                window.dashboardCharts = {
                    trendChart,
                    methodChart
                };
            }
        });
    }
});
