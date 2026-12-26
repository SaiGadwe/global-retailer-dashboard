# Lessons Learned

Key takeaways from building my first end-to-end data analytics project:

1. **Clean one problem at a time.** Putting everything in one big script hid the real bug (thousands commas in strings like `"1,060.22"`). Breaking cleaning into small focused functions made errors immediately obvious.
2. **Never blindly trust import wizards.** The SSMS Import Flat File wizard replaced spaces with underscores, renamed `Exchange_Rates` to `Exchange`, and mis-detected `Zip_Code` as `smallint NOT NULL`. Always inspect `INFORMATION_SCHEMA` or define the table schema explicitly before adding constraints.
3. **Composite foreign key column order matters.** For `FK_Sales_Exchange`, the column order (`Order_Date, Currency_Code`) must match the referenced primary key order (`Date, Currency`).
4. **Avoid many-to-many traps in Power BI.** Because Power BI cannot relate on a composite key in one relationship, connecting `Exchange` only on `Currency` would create a many-to-many join. Leaving it disconnected and handling the lookup in DAX is cleaner.
5. **`CALCULATE` without `KEEPFILTERS` overwrites visual filters.** Without `KEEPFILTERS(Stores[Country] <> "Online")`, every country row in the table showed the exact same total.
6. **Calculated column vs measure.** Row-level logic like `Age` and `Age_Group` belongs in a calculated column; aggregations like revenue and order count belong in measures.
7. **Every toggle button should tell a different story.** A Revenue vs Quantity toggle would just repeat similar visuals. Toggling between **In-Store** and **Online** gives the user genuinely different breakdowns.
8. **Sanity-check currency logic.** If a column is already named `Unit_Price_USD`, do not divide it by an exchange rate again. Always double-check units before publishing headline KPIs.
