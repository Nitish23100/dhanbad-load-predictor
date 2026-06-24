import os
import re

code_html_path = r"d:\AI_ki_ML\DesignUi\main_forecast_dashboard\code.html"
output_path = r"d:\AI_ki_ML\app\static\index.html"

with open(code_html_path, "r", encoding="utf-8") as f:
    html = f.read()

# 1. Replace the "Now (Live)" label with a date-time input
old_origin = """<span class="font-data-md text-data-md text-secondary">Origin: Now (Live)</span>"""
new_origin = """<input type="datetime-local" id="origin-date" value="2017-12-01T00:00" class="bg-transparent border-none outline-none text-secondary font-data-md text-[12px] p-0 focus:ring-0">"""
html = html.replace(old_origin, new_origin)

# 2. Add IDs to weather elements
html = html.replace('<span class="font-display-lg text-display-lg text-on-surface">18°C</span>', 
                    '<span class="font-display-lg text-display-lg text-on-surface" id="weather-temp">--°C</span>')
html = html.replace('<p class="font-body-md text-body-md text-on-surface-variant">Humidity: 84% | Wind: 14km/h NW</p>',
                    '<p class="font-body-md text-body-md text-on-surface-variant" id="weather-desc">Humidity: -- | Wind: --</p>')

# 3. Add ID to weather strip and clear it
weather_strip_regex = r'(<div class="flex gap-1 overflow-x-auto custom-scrollbar pb-2">)[\s\S]*?(</div>\s*</div>\s*<!-- Event/Holiday)'
html = re.sub(weather_strip_regex, r'\1\n<!-- Populated by JS -->\n</div>\n</div>\n<!-- Event/Holiday', html)
html = html.replace('<div class="flex gap-1 overflow-x-auto custom-scrollbar pb-2">', 
                    '<div class="flex gap-1 overflow-x-auto custom-scrollbar pb-2" id="weather-strip">')

# 4. Add ID to holidays list and clear it
holidays_regex = r'(<div class="flex-1 overflow-y-auto custom-scrollbar">)[\s\S]*?(</div>\s*</div>\s*<!-- System Health)'
html = re.sub(holidays_regex, r'\1\n<!-- Populated by JS -->\n</div>\n</div>\n<!-- System Health', html)
html = html.replace('<div class="flex-1 overflow-y-auto custom-scrollbar">',
                    '<div class="flex-1 overflow-y-auto custom-scrollbar" id="holidays-list">')

# 5. Add IDs to stat cards
html = html.replace('<span class="font-data-lg text-display-lg text-on-surface">342.10</span>', 
                    '<span class="font-data-lg text-display-lg text-on-surface" id="stat-f1">--</span>')
html = html.replace('<span class="font-data-lg text-display-lg text-on-surface">218.45</span>', 
                    '<span class="font-data-lg text-display-lg text-on-surface" id="stat-f2">--</span>')
html = html.replace('<span class="font-data-lg text-display-lg text-on-surface">156.92</span>', 
                    '<span class="font-data-lg text-display-lg text-on-surface" id="stat-f3">--</span>')

# 6. Chart SVG IDs
html = html.replace('<svg class="w-full h-full relative z-10"', '<svg id="chart-svg" class="w-full h-full relative z-10"')
html = html.replace('<path d="M60 300 Q 150 250, 250 280 T 450 200 T 650 150 T 850 100 T 1000 80"', '<path id="path-f1" d=""')
html = html.replace('<path d="M60 320 Q 180 340, 300 290 T 500 310 T 700 260 T 900 240 T 1000 220"', '<path id="path-f2" d=""')
html = html.replace('<path d="M60 350 Q 200 330, 350 360 T 550 340 T 750 320 T 950 330 T 1000 310"', '<path id="path-f3" d=""')
html = html.replace('<path class="chart-dashed-line" d="M60 250 Q 150 200, 250 230 T 450 150 T 650 100 T 850 50 T 1000 30"', '<path id="path-total" class="chart-dashed-line transition-all" d=""')

# 7. Tooltip update
old_tooltip = """<rect fill="#1C2126" height="110" stroke="#E8A33D" stroke-width="1" width="140" x="500" y="80"></rect>
<foreignobject height="90" width="120" x="510" y="90">
<div class="flex flex-col gap-1">
<div class="flex items-center gap-2 text-[10px] text-on-surface-variant border-b border-outline-variant pb-1 mb-1">
<i class="fa-solid fa-clock"></i> <span>12:14:08 UTC</span>
</div>
<div class="flex justify-between text-[11px] font-mono">
<span class="text-cyan-400">F1</span> <span class="text-on-surface">342.1 MW</span>
</div>
<div class="flex justify-between text-[11px] font-mono">
<span class="text-purple-500">F2</span> <span class="text-on-surface">218.4 MW</span>
</div>
<div class="flex justify-between text-[11px] font-mono">
<span class="text-emerald-400">F3</span> <span class="text-on-surface">156.9 MW</span>
</div>
<div class="flex justify-between text-[11px] font-mono border-t border-outline-variant pt-1 mt-1 text-secondary">
<span>TOTAL</span> <span>717.4 MW</span>
</div>
</div>
</foreignobject>
<line stroke="#E8A33D" stroke-dasharray="2" stroke-width="1" x1="570" x2="570" y1="20" y2="370"></line>"""

new_tooltip = """<g id="chart-tooltip" style="display: none;" transform="translate(0, 0)">
    <rect fill="#1C2126" height="110" stroke="#E8A33D" stroke-width="1" width="140" x="0" y="80"></rect>
    <foreignObject height="90" width="120" x="10" y="90">
    <div class="flex flex-col gap-1 w-full h-full text-[10px]">
        <div class="flex items-center gap-2 text-on-surface-variant border-b border-outline-variant pb-1 mb-1">
            <i class="fa-solid fa-clock"></i> <span id="tt-time">12:14 UTC</span>
        </div>
        <div class="flex justify-between font-mono">
            <span class="text-cyan-400">F1</span> <span class="text-on-surface" id="tt-f1">--</span>
        </div>
        <div class="flex justify-between font-mono">
            <span class="text-purple-500">F2</span> <span class="text-on-surface" id="tt-f2">--</span>
        </div>
        <div class="flex justify-between font-mono">
            <span class="text-emerald-400">F3</span> <span class="text-on-surface" id="tt-f3">--</span>
        </div>
        <div class="flex justify-between font-mono border-t border-outline-variant pt-1 mt-1 text-secondary">
            <span>TOTAL</span> <span id="tt-total">--</span>
        </div>
    </div>
    </foreignObject>
</g>
<line id="chart-tooltip-line" stroke="#E8A33D" stroke-dasharray="2" stroke-width="1" x1="0" x2="0" y1="20" y2="380" style="display:none; pointer-events: none;"></line>"""

html = html.replace(old_tooltip, new_tooltip)

# 8. JS Injection
js_script = """
    <script>
    document.addEventListener('DOMContentLoaded', () => {
        fetchHolidays();
        generateForecast();
        document.getElementById('origin-date').addEventListener('change', generateForecast);
    });

    async function fetchHolidays() {
        try {
            const res = await fetch('/api/holidays');
            const data = await res.json();
            const list = document.getElementById('holidays-list');
            list.innerHTML = '';
            
            const upcoming = data.filter(h => h.date >= '2017-11-01');
            upcoming.slice(0, 10).forEach(h => {
                let icon = 'fa-circle-exclamation text-secondary';
                let bgClass = '';
                if(h.type.includes('National')) {
                    icon = 'fa-flag text-tertiary';
                    bgClass = 'bg-tertiary-container/20';
                }
                
                let [year, month, day] = h.date.split('-');
                let months = ['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'];
                let dateStr = months[parseInt(month)-1] + ' ' + day;

                list.innerHTML += `
                <div class="p-panel-padding border-b border-outline-variant flex gap-4 items-start ${bgClass}">
                    <div class="text-on-surface-variant font-mono text-[11px] pt-1 w-10 shrink-0">${dateStr}</div>
                    <div class="flex-1">
                        <h4 class="font-label-caps text-label-caps text-on-surface uppercase">${h.name}</h4>
                        <p class="text-[12px] text-on-surface-variant leading-snug">Type: ${h.type}</p>
                    </div>
                    <i class="fa-solid ${icon} mt-1 text-[10px]"></i>
                </div>
                `;
            });
        } catch(e) {
            console.error("Failed to load holidays", e);
        }
    }

    async function generateForecast() {
        const originInput = document.getElementById('origin-date').value;
        const origin = originInput.length === 16 ? originInput + ':00' : originInput;
        
        try {
            const weatherRes = await fetch(`/api/weather?origin=${origin}`);
            if (weatherRes.ok) {
                const weatherData = await weatherRes.json();
                updateWeatherUI(weatherData);
            }
            
            const forecastRes = await fetch(`/api/forecast?origin=${origin}`);
            if (forecastRes.ok) {
                const forecastData = await forecastRes.json();
                updateForecastUI(forecastData);
            }
        } catch(e) {
            console.error(e);
        }
    }

    function updateWeatherUI(data) {
        const avg = arr => (arr.reduce((a,b)=>a+b,0)/arr.length).toFixed(1);
        document.getElementById('weather-temp').innerText = Math.round(avg(data.temperature)) + '°C';
        document.getElementById('weather-desc').innerText = `Humidity: ${Math.round(avg(data.humidity))}% | Wind: ${Math.round(avg(data.wind_speed))}km/h`;
        
        const strip = document.getElementById('weather-strip');
        strip.innerHTML = '';
        for(let i=0; i<10; i++) {
            const d = new Date(data.timestamps[i]);
            const timeStr = d.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
            const temp = Math.round(data.temperature[i]);
            let icon = 'fa-cloud';
            if (data.cloud_cover[i] < 20) icon = 'fa-sun text-secondary';
            else if (data.cloud_cover[i] < 60) icon = 'fa-cloud-sun text-on-surface';
            else if (data.humidity[i] > 85) icon = 'fa-cloud-rain text-tertiary';
            
            strip.innerHTML += `
            <div class="flex-shrink-0 w-16 p-2 bg-surface-container border border-outline-variant flex flex-col items-center gap-2">
                <span class="font-data-md text-data-md text-[11px]">${timeStr}</span>
                <i class="fa-solid ${icon} text-on-surface-variant"></i>
                <span class="font-label-caps text-label-caps">${temp}°</span>
            </div>
            `;
        }
    }

    function updateForecastUI(data) {
        document.getElementById('stat-f1').innerText = data.F1[0].toFixed(2);
        document.getElementById('stat-f2').innerText = data.F2[0].toFixed(2);
        document.getElementById('stat-f3').innerText = data.F3[0].toFixed(2);
        
        document.getElementById('path-f1').setAttribute('d', generateSvgPath(data.F1));
        document.getElementById('path-f2').setAttribute('d', generateSvgPath(data.F2));
        document.getElementById('path-f3').setAttribute('d', generateSvgPath(data.F3));
        document.getElementById('path-total').setAttribute('d', generateSvgPath(data.total));
        
        window.currentForecastData = data;
    }

    function generateSvgPath(dataArray) {
        if (!dataArray || dataArray.length === 0) return "";
        let path = "";
        let maxVal = 1000; 
        for(let i = 0; i < dataArray.length; i++) {
            let x = 60 + (i / (dataArray.length - 1)) * 940;
            let y = 380 - (dataArray[i] / maxVal) * 360;
            if (i === 0) path += `M ${x} ${y} `;
            else path += `L ${x} ${y} `;
        }
        return path;
    }

    const svgEl = document.getElementById('chart-svg');
    const tooltip = document.getElementById('chart-tooltip');
    const tooltipLine = document.getElementById('chart-tooltip-line');
    
    svgEl.addEventListener('mousemove', (e) => {
        if (!window.currentForecastData) return;
        let rect = svgEl.getBoundingClientRect();
        let x = e.clientX - rect.left;
        let y = e.clientY - rect.top;
        
        let svgX = (x / rect.width) * 1000;
        
        if (svgX >= 60 && svgX <= 1000) {
            let ratio = (svgX - 60) / 940;
            let index = Math.round(ratio * (window.currentForecastData.total.length - 1));
            index = Math.max(0, Math.min(window.currentForecastData.total.length - 1, index));
            
            let snappedX = 60 + (index / (window.currentForecastData.total.length - 1)) * 940;
            
            tooltipLine.setAttribute('x1', snappedX);
            tooltipLine.setAttribute('x2', snappedX);
            tooltipLine.style.display = 'block';
            
            let tX = snappedX + 10;
            if (tX > 850) tX = snappedX - 150;
            
            tooltip.setAttribute('transform', `translate(${tX}, 0)`);
            
            let d = new Date(window.currentForecastData.timestamps[index]);
            document.getElementById('tt-time').innerText = d.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}) + ' UTC';
            document.getElementById('tt-f1').innerText = window.currentForecastData.F1[index].toFixed(1) + ' MW';
            document.getElementById('tt-f2').innerText = window.currentForecastData.F2[index].toFixed(1) + ' MW';
            document.getElementById('tt-f3').innerText = window.currentForecastData.F3[index].toFixed(1) + ' MW';
            document.getElementById('tt-total').innerText = window.currentForecastData.total[index].toFixed(1) + ' MW';
            
            tooltip.style.display = 'block';
        } else {
            tooltip.style.display = 'none';
            tooltipLine.style.display = 'none';
        }
    });
    
    svgEl.addEventListener('mouseleave', () => {
        tooltip.style.display = 'none';
        tooltipLine.style.display = 'none';
    });
    </script>
</body>
"""

html = html.replace('</body>', js_script)

# Add pointer-events to prevent tooltip intercepting hover
html = html.replace('id="chart-tooltip"', 'id="chart-tooltip" style="display: none; pointer-events: none;"')

with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)
print("done")
