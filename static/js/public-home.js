document.addEventListener('DOMContentLoaded', () => {
    const quoteSlides = [...document.querySelectorAll('[data-quote-slide]')];
    const quoteIndex = document.querySelector('#quote-index');
    const quoteProgress = document.querySelector('#quote-progress-bar');
    let activeQuote = 0;

    if (quoteSlides.length) {
        const showQuote = (index) => {
            quoteSlides.forEach((slide, slideIndex) => slide.classList.toggle('is-active', slideIndex === index));
            if (quoteIndex) quoteIndex.textContent = String(index + 1).padStart(2, '0');
            if (quoteProgress) {
                quoteProgress.classList.remove('is-running');
                void quoteProgress.offsetWidth;
                quoteProgress.classList.add('is-running');
            }
        };
        showQuote(0);
        window.setInterval(() => {
            activeQuote = (activeQuote + 1) % quoteSlides.length;
            showQuote(activeQuote);
        }, 8000);
    }

    const weatherTemperature = document.querySelector('#weather-temperature');
    const weatherLocation = document.querySelector('#weather-location');
    const weatherNote = document.querySelector('#weather-note');
    const weatherSymbol = document.querySelector('.weather-symbol i');
    const fallback = { latitude: -15.4167, longitude: 28.2833, label: 'Lusaka, Zambia' };
    const weatherLabels = {
        0: ['Clear skies', 'fa-sun'], 1: ['Mainly clear', 'fa-cloud-sun'], 2: ['Partly cloudy', 'fa-cloud-sun'], 3: ['Overcast', 'fa-cloud'],
        45: ['Foggy', 'fa-smog'], 48: ['Foggy', 'fa-smog'], 51: ['Light drizzle', 'fa-cloud-rain'], 53: ['Drizzle', 'fa-cloud-rain'], 55: ['Heavy drizzle', 'fa-cloud-rain'],
        61: ['Light rain', 'fa-cloud-showers-heavy'], 63: ['Rain', 'fa-cloud-showers-heavy'], 65: ['Heavy rain', 'fa-cloud-showers-heavy'], 80: ['Showers', 'fa-cloud-showers-heavy'], 81: ['Showers', 'fa-cloud-showers-heavy'], 82: ['Heavy showers', 'fa-cloud-showers-heavy'],
        95: ['Thunderstorms', 'fa-cloud-bolt'], 96: ['Thunderstorms', 'fa-cloud-bolt'], 99: ['Thunderstorms', 'fa-cloud-bolt'],
    };

    const loadWeather = async (location, usedFallback = false) => {
        try {
            const url = new URL('https://api.open-meteo.com/v1/forecast');
            url.search = new URLSearchParams({ latitude: location.latitude, longitude: location.longitude, current: 'temperature_2m,apparent_temperature,weather_code', timezone: 'auto' });
            const response = await fetch(url);
            if (!response.ok) throw new Error('Weather request failed');
            const data = await response.json();
            const current = data.current || {};
            const [label, icon] = weatherLabels[current.weather_code] || ['Current conditions', 'fa-sun'];
            if (weatherTemperature) weatherTemperature.textContent = `${Math.round(current.temperature_2m ?? 0)}°C · ${label}`;
            if (weatherSymbol) weatherSymbol.className = `fa-solid ${icon}`;
            if (weatherLocation) weatherLocation.textContent = location.label || 'Your local area';
            if (weatherNote) weatherNote.textContent = usedFallback ? 'Lusaka fallback · location access was not available' : 'Local forecast · location is used only for weather';
        } catch (error) {
            if (weatherTemperature) weatherTemperature.textContent = 'Weather unavailable';
            if (weatherLocation) weatherLocation.textContent = 'Please try again later';
            if (weatherNote) weatherNote.textContent = 'The rest of the page is still available.';
        }
    };

    const useLocation = (position) => {
        const location = { latitude: position.coords.latitude, longitude: position.coords.longitude, label: 'Your local area' };
        loadWeather(location);
    };
    const useFallback = () => loadWeather(fallback, true);
    if (navigator.geolocation) navigator.geolocation.getCurrentPosition(useLocation, useFallback, { enableHighAccuracy: false, timeout: 5000, maximumAge: 900000 });
    else useFallback();

    const newsTrack = document.querySelector('#news-track');
    const loadNews = async () => {
        if (!newsTrack) return;
        try {
            const response = await fetch('/api/public-news/', { headers: { Accept: 'application/json' } });
            if (!response.ok) throw new Error('News request failed');
            const data = await response.json();
            const items = data.items || [];
            const renderItems = () => items.map((item) => {
                const link = document.createElement('a');
                link.className = 'news-item';
                link.href = item.link;
                link.target = '_blank';
                link.rel = 'noopener noreferrer';
                link.textContent = item.title;
                const source = document.createElement('span');
                source.className = 'news-source';
                source.textContent = item.source || 'Public source';
                link.appendChild(source);
                return link;
            });
            newsTrack.replaceChildren(...renderItems());
            if (items.length > 1) newsTrack.append(...renderItems());
        } catch (error) {
            newsTrack.innerHTML = '<a class="news-item" href="https://www.bbc.com/news/world/africa" target="_blank" rel="noopener noreferrer">Visit BBC Africa for trusted regional headlines.</a>';
        }
    };
    loadNews();
});
