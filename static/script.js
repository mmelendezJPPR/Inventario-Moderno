  // Auto-fill current datetime for relevant fields
        document.addEventListener('DOMContentLoaded', function() {
            const now = new Date();
            const nowString = now.toISOString().slice(0, 16);
            
            document.getElementById('addedOn').value = nowString;
            document.getElementById('lastUpdated').value = nowString;
            document.getElementById('timeStamp').value = nowString;
        });

        // Form validation and submission
        document.getElementById('inventoryForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Basic validation
            const requiredFields = ['assetId', 'description'];
            let isValid = true;
            
            requiredFields.forEach(fieldId => {
                const field = document.getElementById(fieldId);
                if (!field.value.trim()) {
                    field.style.borderColor = '#e74c3c';
                    isValid = false;
                } else {
                    field.style.borderColor = '#e9ecef';
                }
            });
            
            if (isValid) {
                // Collect form data
                const formData = new FormData(this);
                const data = Object.fromEntries(formData);
                
                // Here you would typically send the data to your backend
                console.log('Form data:', data);
                
                alert('Activo registrado exitosamente!');
                resetForm();
            } else {
                alert('Por favor complete todos los campos requeridos.');
            }
        });

        function resetForm() {
            document.getElementById('inventoryForm').reset();
            
            // Reset datetime fields
            const now = new Date();
            const nowString = now.toISOString().slice(0, 16);
            
            document.getElementById('addedOn').value = nowString;
            document.getElementById('lastUpdated').value = nowString;
            document.getElementById('timeStamp').value = nowString;
        }

        function saveAsDraft() {
            const formData = new FormData(document.getElementById('inventoryForm'));
            const data = Object.fromEntries(formData);
            
            // Save to localStorage as draft
            localStorage.setItem('inventoryDraft', JSON.stringify(data));
            alert('Borrador guardado exitosamente!');
        }

        // Load draft if exists
        window.addEventListener('load', function() {
            const draft = localStorage.getItem('inventoryDraft');
            if (draft && confirm('Se encontró un borrador guardado. ¿Desea cargarlo?')) {
                const data = JSON.parse(draft);
                
                Object.keys(data).forEach(key => {
                    const field = document.getElementById(key);
                    if (field) {
                        if (field.type === 'checkbox') {
                            field.checked = data[key] === 'on';
                        } else {
                            field.value = data[key];
                        }
                    }
                });
            }
        });

        // Auto-update warranty end date based on start date (assuming 1 year warranty)
        document.getElementById('warrantyStartDate').addEventListener('change', function() {
            if (this.value) {
                const startDate = new Date(this.value);
                const endDate = new Date(startDate.getFullYear() + 1, startDate.getMonth(), startDate.getDate());
                document.getElementById('warrantyEndDate').value = endDate.toISOString().slice(0, 10);
            }
        });

        // Format cost input
        document.getElementById('cost').addEventListener('input', function() {
            if (this.value) {
                this.value = parseFloat(this.value).toFixed(2);
            }
        });