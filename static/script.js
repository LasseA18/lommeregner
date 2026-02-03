let display = document.getElementById('display');
let expressionDisplay = document.getElementById('expression');
let currentExpression = '';

function appendToDisplay(value) {
    currentExpression += value;
    updateDisplay();
}

function deleteChar() {
    currentExpression = currentExpression.slice(0, -1);
    updateDisplay();
}

function clearDisplay() {
    currentExpression = '';
    display.textContent = '0';
    expressionDisplay.textContent = '';
}

function updateDisplay() {
    if (currentExpression === '') {
        display.textContent = '0';
        expressionDisplay.textContent = '';
    } else {
        // Format the expression for display
        let formatted = currentExpression
            .replace(/\*/g, '×')
            .replace(/\//g, '÷')
            .replace(/-/g, '−');
        
        expressionDisplay.textContent = formatted;
        display.textContent = formatted;
    }
}

async function calculateResult() {
    if (currentExpression === '') return;

    try {
        const response = await fetch('/api/calc', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ expression: currentExpression })
        });

        const data = await response.json();

        if (response.ok) {
            currentExpression = data.result.toString();
            expressionDisplay.textContent = data.expression
                .replace(/\*/g, '×')
                .replace(/\//g, '÷')
                .replace(/-/g, '−');
            display.textContent = formatNumber(data.result);
        } else {
            display.textContent = 'Fejl: ' + data.detail;
            currentExpression = '';
        }
    } catch (error) {
        display.textContent = 'Fejl';
        console.error('Error:', error);
        currentExpression = '';
    }
}

function formatNumber(num) {
    if (Number.isInteger(num)) {
        return num.toString();
    } else {
        return parseFloat(num.toFixed(10)).toString();
    }
}

// Allow keyboard input
document.addEventListener('keydown', function(event) {
    const key = event.key;
    
    if (key >= '0' && key <= '9') {
        appendToDisplay(key);
    } else if (key === '+' || key === '-' || key === '*' || key === '/') {
        event.preventDefault();
        appendToDisplay(key);
    } else if (key === '.') {
        appendToDisplay(key);
    } else if (key === '(' || key === ')') {
        appendToDisplay(key);
    } else if (key === 'Enter' || key === '=') {
        event.preventDefault();
        calculateResult();
    } else if (key === 'Backspace') {
        event.preventDefault();
        deleteChar();
    } else if (key === 'Escape') {
        clearDisplay();
    }
});
