# Week 2 Summary

## Key Findings
1. **Total Orders:** 5  
2. **Total Users:** 4  
3. **Data Quality Issues:**  
   - `amount`: 1 invalid value (`not_a_number`) → set to `NaN`.  
   - `quantity`: 1 missing value → set to `NaN`.  
   - `created_at`: 1 invalid date (`not_a_date`) → set to `NaT`.  
   - `status`: inconsistent capitalization (`Paid`, `paid`, `PAID`) → normalized.  

4. **Refunds:**  
   - Order `A0003` is a refund.  
   - Refund rate = 1 / 5 = 20%.  

5. **User-Country Match:**  
   - All orders link to a valid user.  
   - Country coverage = 100%.  

---

## Definitions
- **Revenue:** Sum of valid `amount` in paid orders = 12.50 + 8.00 + 25.00 + 100.00 = 145.50  
- **Refund Rate:** refunds / total orders = 1 / 5 = 20%  
- **Outliers:** Winsorized `amount` at 1.5 IQR to handle extreme values.  

---

## Data Quality Caveats
- `amount` missing/invalid: 1/5 orders → 20%  
- `quantity` missing: 1/5 orders → 20%  
- `created_at` missing/invalid: 1/5 orders → 20%  
- Status column required normalization.  

---

## Next Questions
1. Are there more outliers in larger datasets?  
2. How does country affect refunds?  
3. Are there patterns in late signups vs order activity?  
