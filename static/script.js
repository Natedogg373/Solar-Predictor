// Form submission handler
document.getElementById('solarForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    const data = Object.fromEntries(formData);
    
    // Show loading state
    showLoading();
    
    try {
        const response = await fetch('/calculate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            displayResults(result);
        } else {
            throw new Error(result.error || 'Calculation failed');
        }
        
    } catch (error) {
        alert('Error: ' + error.message);
        hideLoading();
    }
});

function showLoading() {
    document.getElementById('inputForm').style.display = 'none';
    document.getElementById('loading').style.display = 'block';
    document.getElementById('calculateBtn').disabled = true;
}

function hideLoading() {
    document.getElementById('loading').style.display = 'none';
    document.getElementById('calculateBtn').disabled = false;
}

function displayResults(result) {
    // Update key metrics
    document.getElementById('systemSize').textContent = `${result.system_size_kw} kW`;
    document.getElementById('annualSavings').textContent = `$${result.savings.annual_savings.toLocaleString()}`;
    document.getElementById('paybackYears').textContent = `${result.roi.payback_years} years`;
    document.getElementById('lifetimeSavings').textContent = `$${result.savings.lifetime_savings.toLocaleString()}`;
    
    // Update detailed results
    document.getElementById('estimatedPanels').textContent = result.estimated_panels;
    document.getElementById('annualProduction').textContent = `${result.annual_production_kwh.toLocaleString()} kWh`;
    document.getElementById('roofArea').textContent = `${result.roof_area_sqft.toLocaleString()} sq ft`;
    document.getElementById('grossCost').textContent = `$${result.costs.gross_cost.toLocaleString()}`;
    document.getElementById('federalCredit').textContent = `$${result.costs.federal_credit.toLocaleString()}`;
    document.getElementById('netCost').textContent = `$${result.costs.net_cost.toLocaleString()}`;
    document.getElementById('monthlySavings').textContent = `$${result.savings.monthly_savings.toLocaleString()}`;
    
    // Update ROI
    document.getElementById('roiRating').textContent = result.roi.roi_rating.toUpperCase();
    document.getElementById('roiPercentage').textContent = `${result.roi.roi_percentage}% ROI`;
    
    // Style ROI badge based on rating
    const roiBadge = document.getElementById('roiBadge');
    roiBadge.style.borderColor = getROIColor(result.roi.roi_rating);
    
    // Show results
    hideLoading();
    document.getElementById('resultsContainer').style.display = 'block';
}

function getROIColor(rating) {
    switch(rating) {
        case 'excellent': return '#10b981';
        case 'good': return '#3b82f6';
        case 'fair': return '#f59e0b';
        default: return '#6b7280';
    }
}

function showForm() {
    document.getElementById('resultsContainer').style.display = 'none';
    document.getElementById('inputForm').style.display = 'block';
    document.getElementById('solarForm').reset();
}

// Add some interactive elements
document.addEventListener('DOMContentLoaded', function() {
    // Add real-time validation
    const inputs = document.querySelectorAll('input, select');
    inputs.forEach(input => {
        input.addEventListener('blur', function() {
            if (!this.checkValidity()) {
                this.style.borderColor = '#e53e3e';
            } else {
                this.style.borderColor = '#e2e8f0';
            }
        });
    });
});