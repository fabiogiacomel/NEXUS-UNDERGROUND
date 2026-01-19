<template>
  <div class="telemetry-panel">
    <h3>SQUAD ALIGNMENT (RADAR)</h3>
    <div class="chart-container">
        <Radar :data="chartData" :options="chartOptions" />
    </div>
    
    <h3>THREAT LEVEL</h3>
    <div class="threat-meter">
        <div class="level-bar" :style="{ width: threatLevel + '%' }"></div>
        <span>{{ threatLevel }}%</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Radar } from 'vue-chartjs'
import { Chart as ChartJS, RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend } from 'chart.js'

ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend)

const props = defineProps(['roster'])

const chartData = computed(() => {
    const hackers = props.roster.filter(o => o.alignment === 'LAWFUL').length
    const crackers = props.roster.filter(o => o.alignment === 'CHAOTIC').length
    const neutral = props.roster.filter(o => o.alignment === 'NEUTRAL').length
    
    return {
        labels: ['Hacker (Lawful)', 'Cracker (Chaotic)', 'Script Kiddie (Neutral)'],
        datasets: [{
            label: 'Alignment Distribution',
            backgroundColor: 'rgba(0, 255, 0, 0.2)',
            borderColor: '#0f0',
            pointBackgroundColor: '#0f0',
            pointBorderColor: '#fff',
            pointHoverBackgroundColor: '#fff',
            pointHoverBorderColor: '#0f0',
            data: [hackers, crackers, neutral]
        }]
    }
})

const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
        r: {
             angleLines: { color: '#333' },
             grid: { color: '#333' },
             pointLabels: { color: '#0f0', font: { family: 'Courier New' } },
             ticks: { display: false }
        }
    },
    plugins: {
        legend: { display: false }
    }
}

const threatLevel = computed(() => {
    // Artificial calculation based on Crackers
    const total = props.roster.length || 1
    const crackers = props.roster.filter(o => o.alignment === 'CHAOTIC').length
    return Math.min(100, Math.round((crackers / total) * 100))
})
</script>

<style scoped>
.telemetry-panel {
    background: #050505;
    border: 1px solid #333;
    padding: 15px;
    height: 100%;
}

h3 { color: #888; border-left: 2px solid #0f0; padding-left: 10px; margin-bottom: 20px; font-size: 0.9rem; }

.chart-container {
    height: 250px;
    margin-bottom: 30px;
}

.threat-meter {
    background: #222;
    height: 30px;
    position: relative;
    border: 1px solid #555;
}
.level-bar {
    height: 100%;
    background: linear-gradient(90deg, #0f0, #ff0, #f00);
    transition: width 1s;
}
span {
    position: absolute;
    right: 10px;
    top: 5px;
    color: #fff;
    font-weight: bold;
}
</style>
