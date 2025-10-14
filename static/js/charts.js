// Chart utilities and configurations
class TrendPulseCharts {
    static createEngagementChart(ctx, data) {
        return new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                datasets: [{
                    label: 'Engagement Rate',
                    data: data,
                    borderColor: '#4361ee',
                    backgroundColor: 'rgba(67, 97, 238, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    }

    static createPlatformComparisonChart(ctx, platforms, data) {
        return new Chart(ctx, {
            type: 'bar',
            data: {
                labels: platforms,
                datasets: [{
                    label: 'Performance Score',
                    data: data,
                    backgroundColor: platforms.map(p => this.getPlatformColor(p))
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    }

    static createDemographicChart(ctx, labels, data) {
        return new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: data,
                    backgroundColor: [
                        '#4361ee',
                        '#3a0ca3',
                        '#7209b7',
                        '#f72585',
                        '#4cc9f0'
                    ]
                }]
            },
            options: {
                responsive: true,
                cutout: '70%'
            }
        });
    }

    static getPlatformColor(platform) {
        const colors = {
            'youtube': '#FF0000',
            'instagram': '#E1306C',
            'twitter': '#1DA1F2',
            'linkedin': '#0A66C2',
            'tiktok': '#000000',
            'whatsapp': '#25D366',
            'facebook': '#1877F2'
        };
        return colors[platform.toLowerCase()] || '#6c757d';
    }
}