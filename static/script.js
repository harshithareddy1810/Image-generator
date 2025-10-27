document.addEventListener('DOMContentLoaded', () => {
	const form = document.getElementById('promptForm');
	const promptInput = document.getElementById('promptInput');
	const status = document.getElementById('status');
	const img = document.getElementById('generatedImage');
	const generateBtn = document.getElementById('generateBtn');
	const loadingSpinner = document.getElementById('loadingSpinner');

	form.addEventListener('submit', async (e) => {
		e.preventDefault();
		const prompt = promptInput.value.trim();
		if (!prompt) return;

		// Show loading state
		status.textContent = '';
		img.style.display = 'none';
		loadingSpinner.style.display = 'block';
		generateBtn.disabled = true;
		generateBtn.style.opacity = '0.6';
		generateBtn.style.cursor = 'not-allowed';

		try {
			const res = await fetch('/generate', {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ prompt })
			});

			if (!res.ok) throw new Error(await res.text());
			const data = await res.json();

			// Hide loading
			loadingSpinner.style.display = 'none';

			if (data.image) {
				img.src = data.image;
				img.style.display = 'block';
				status.textContent = '✅ Image generated successfully!';
				status.style.color = '#10b981';
			} else {
				status.textContent = '⚠️ No image returned';
				status.style.color = '#f59e0b';
			}
		} catch (err) {
			loadingSpinner.style.display = 'none';
			status.textContent = '❌ Error: ' + err.message;
			status.style.color = '#ef4444';
		} finally {
			generateBtn.disabled = false;
			generateBtn.style.opacity = '1';
			generateBtn.style.cursor = 'pointer';
		}
	});
});
