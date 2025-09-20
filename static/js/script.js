// static/js/script.js

document.addEventListener('DOMContentLoaded', function() {
    const roleSelector = document.getElementById('role');
    const storeNameDiv = document.getElementById('vendor-fields');

    if (roleSelector) {
        roleSelector.addEventListener('change', function() {
            if (this.value === 'vendor') {
                storeNameDiv.style.display = 'block';
            } else {
                storeNameDiv.style.display = 'none';
            }
        });
    }
});