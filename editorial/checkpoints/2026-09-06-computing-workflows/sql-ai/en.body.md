<h2 id="intuition">Two readings should not become six</h2>

A workshop wants to predict whether a press will need attention. At prediction time 10, the database contains two eligible sensor readings and three maintenance tickets. Join all three tables and count the sensor IDs: the answer is six. The query runs successfully. The feature is wrong.

SQL describes a requested result over tables. For AI work, the first question is what one output row represents. Here it is **one prediction occasion**, identified by `prediction_id`, rather than one machine or one sensor event. The same press can have predictions at times 10 and 20 with different information available.

We will build that table in an actual in-memory SQLite database, preserve predictions with no history, and keep future labels separate. The naive join supplies a useful baseline: its wrong counts are small enough to inspect by hand.

<h2 id="theory">Keys, multiplicity and time determine the feature</h2>

### Establish the output unit

`predictions` stores a unique prediction ID, an entity and a prediction time. `sensors` and `tickets` each have their own unique event ID. An entity may occur many times in all three tables. Joining on entity alone therefore does not establish a one-to-one relationship.

For a prediction p, let a and b be the numbers of eligible sensor and ticket rows. An inner join of both histories contains every matching pair:

$$N_{\mathrm{joined}}(p)=a_p b_p.$$

Our fixture has a=2 and b=3. Each sensor appears three times; each ticket appears twice. The correct fix is to aggregate each history **at prediction-ID level**, then join those summaries. `DISTINCT` is not a general repair: two different sensor events may legitimately have the same measured value.

SQLite describes joins through their Cartesian combinations and filters. Its logical description does not require the engine to materialize the entire Cartesian product. Output order also needs an explicit `ORDER BY`; our unique prediction ID breaks ties. [SELECT semantics](https://www.sqlite.org/lang_select.html)

### Use the information that existed at the decision

Every timestamp in this example is an integer minute on one shared clock. A sensor record has both an occurrence time and the time it became available to the prediction system. For prediction p on entity e, the eligible set is:

$$S_p=\{r:r.\mathrm{entity}=e_p,\ r.\mathrm{occurred\_at}<t_p,\ r.\mathrm{available\_at}<t_p\}.$$

Strict inequalities exclude records at the prediction boundary. A reading taken at time 4 but delivered at time 15 cannot inform a prediction made at 10. It may inform one made at 20. Keeping only the occurrence condition would rewrite what the earlier system knew. This is a data-contract choice, not a property SQL can infer.

The program allows either order of the two timestamps and checks both. If a real source guarantees that delivery follows occurrence, validate that extra invariant upstream. Corrections to historical values also need versioned records: a trustworthy availability timestamp cannot rescue an overwritten value.

### Preserve absence without inventing a measurement

The left join inside each summary preserves a prediction even when no history matches. Count the non-null event ID, not `COUNT(*)`, which would count the placeholder row. In SQLite, `COUNT(column)` skips nulls; `SUM` and `AVG` return null when there are no non-null inputs. We retain that distinction. [Aggregate functions](https://www.sqlite.org/lang_aggfunc.html)

$$f_p=\begin{cases}(|S_p|,\ \sum_{r\in S_p}r.\mathrm{value},\ |S_p|^{-1}\sum_{r\in S_p}r.\mathrm{value})&|S_p|>0,\\(0,\ \mathrm{NULL},\ \mathrm{NULL})&|S_p|=0.\end{cases}$$

No reading is different from a reading of zero. Python receives SQL `NULL` as `None`. An imputation rule, if needed, belongs to a later fitted preprocessing step.

The time filters belong in the left join's `ON` clause. Moving them into `WHERE` rejects the null-extended rows and loses predictions without history. [Outer joins and filtering](https://www.sqlite.org/lang_select.html#whereclause)

<h2 id="implementation">Build and inspect a point-in-time table</h2>

This complete Python 3.12 program uses only the standard library. Each input table is a list or tuple of at most 1,000 rows; IDs and entity names are nonempty strings of at most 40 characters. Times are integers from 0 to 1,000,000, readings are integers from −1,000 to 1,000, and labels are exactly integer 0 or 1. Booleans and wrong row widths are rejected. Empty tables are valid. A history for an entity with no prediction is allowed and contributes nothing.

Primary keys reject duplicate IDs. Targets reference prediction IDs and must have a known time strictly after their prediction; labels may be absent. This simplified contract does not define a clinical or industrial outcome window. Features never read the target table.

All inserts form one transaction after schema creation. `with con` commits or rolls back that transaction; `closing` separately releases the connection. Foreign-key enforcement is enabled and checked before insertion. Bound `?` parameters carry values, including the optional entity filter, while the SQL structure stays fixed. [Python sqlite3](https://docs.python.org/3.12/library/sqlite3.html) · [SQLite foreign keys](https://www.sqlite.org/foreignkeys.html)

@@CODE@@

Output:

@@OUTPUT@@

The tuple fields are prediction ID, entity, prediction time, sensor count, sensor sum, sensor mean and ticket count. At time 10 the eligible readings are 4 and 8: count 2, sum 12, mean 6. At time 20 the delayed 100 and boundary reading 12 have become eligible: count 4, sum 124, mean 31. The lamp and time-zero prediction survive with no history. The deliberately raw join reports `(6,36,6)` for the first prediction.

Each left-joined summary has exactly one group per selected prediction, including unmatched ones. Their final joins are therefore one-to-one on the unique prediction ID. This establishes the promised output cardinality. Selecting one entity does not alter another prediction's history, and sorting the returned rows does not make their IDs into features.

With P predictions, S sensor rows and T ticket rows, the two history joins have at most `P*max(1,S)` and `P*max(1,T)` logical rows before grouping, rather than joining both histories into as many as `P*S*T` rows. This is a cardinality bound, not a guaranteed running time or peak-memory measurement: SQLite may choose indexes, scans and temporary grouping structures. The Python result occupies `O(P)` rows; the in-memory database stores the input and its indexes. For larger tables, inspect the actual query plan and appropriate entity/time indexes. An index does not correct a wrong join.

<h2 id="limitations">A valid table can still describe the wrong experiment</h2>

The database constraints protect declared structure. Python validation supplies the stronger numeric and label-timing rules; arbitrary later SQL writes can bypass those rules, so `features` expects the unmodified database returned by `database`. The foreign key ensures a target has an existing prediction, not that the label was measured correctly. Its primary key ensures at most one target, not that every prediction has one.

The supplied bounds keep integer feature sums exact and small; averages are floating-point values. Larger values, nullable raw readings, different SQL engines or timestamp types require a revised contract. `NULL` may have several business meanings, so a count column is useful context rather than a full missingness model.

No model is trained here. Export labels by prediction ID, define a training and evaluation split, and fit any preprocessing only within training. Repeated predictions for one machine may share history; a random row split can answer a different question from evaluation on future times or unseen machines. A clean query alone does not establish generalization.

Parameter binding protects value boundaries; it is not a mechanism for accepting arbitrary table names or SQL fragments. This program uses fixed schema names and creates no files, network connections or external database changes.

<h2 id="exercises">Audit the row before fitting the model</h2>

1. **Count the fanout.** Two sensors and three tickets match one prediction. What does the raw inner join count, and would `SUM(DISTINCT value)` always repair its sensor sum?

<details>
<summary>Trace an event through the join</summary>

<strong>Answer:</strong> It contains six rows, so both event-ID counts are six. Each sensor value is repeated three times. `SUM(DISTINCT value)` would wrongly merge two legitimate readings with equal values; aggregate the sensor history independently by prediction ID instead.

</details>

2. **Place a delayed reading.** A reading occurs at 4, becomes available at 15, and predictions happen at 10, 15 and 20. Which predictions can use it?

<details>
<summary>Apply both strict inequalities</summary>

<strong>Answer:</strong> Only time 20. It is unavailable at 10 and exactly on the excluded availability boundary at 15. Occurrence time alone would incorrectly include it in both earlier predictions.

</details>

3. **Keep an empty history.** What should the sensor count and mean be for the lamp? What happens if the right-hand time conditions move from `ON` into `WHERE`?

<details>
<summary>Follow the null-extended row</summary>

<strong>Answer:</strong> Count zero and mean `NULL`, represented as `None` in Python. The lamp remains a prediction. With the time conditions in `WHERE`, comparisons involving the unmatched null values are not true, so that row is removed; `COUNT(*)` inside the original left-join group would instead misleadingly count one row.

</details>

4. **Separate labels from features.** Why does the target primary key plus foreign key not guarantee a complete training dataset?

<details>
<summary>Distinguish uniqueness from coverage</summary>

<strong>Answer:</strong> They prevent duplicate target IDs and targets for nonexistent predictions. They do not require a target for every prediction; `p4` has none. Check label coverage explicitly and choose how to handle unlabeled predictions. Joining only labeled rows changes the selected population, and future labels must remain outside the feature query.

</details>

<h2 id="research">Follow the query from meaning to execution</h2>

The SQLite [SELECT specification](https://www.sqlite.org/lang_select.html) explains multiplicity and filtering; its [aggregate reference](https://www.sqlite.org/lang_aggfunc.html) explains how absence affects counts and averages. Together they provide a precise way to review a feature table before discussing query speed. [Foreign-key documentation](https://www.sqlite.org/foreignkeys.html) adds structural integrity, while the [Python interface](https://docs.python.org/3.12/library/sqlite3.html) makes parameter binding and transaction boundaries explicit.

Continue with [data leakage](/en/catalogue/?q=data-leakage#data-leakage) for experimental consequences and [dataframes](/en/catalogue/?q=dataframes#dataframes) for labeled in-memory operations. The transferable habit is to preserve one declared row unit and one declared information boundary through every transformation.
