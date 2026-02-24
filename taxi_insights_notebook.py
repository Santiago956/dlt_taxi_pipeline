import marimo

__generated_with = "0.19.11"
app = marimo.App(width="medium")


@app.cell
def _(mo):
    mo.md("""
    # NYC Taxi Dataset: Key Findings

    This notebook reads the dlt-loaded DuckDB dataset using Ibis and visualizes
    key patterns in trip volume, fares, and payment behavior.
    """)
    return


@app.cell
def _():
    import marimo as mo
    import dlt
    import ibis
    import plotly.express as px

    return dlt, ibis, mo, px


@app.cell
def _(dlt):
    pipeline = dlt.pipeline(pipeline_name="taxi_pipeline", destination="duckdb")
    dataset = pipeline.dataset()
    con = dataset.ibis()
    trips = con.table("nyc_taxi_trips")
    return (trips,)


@app.cell
def _(mo, trips):
    summary = trips.aggregate(
        total_trips=trips.count(),
        avg_fare=trips.fare_amt.mean(),
        avg_distance=trips.trip_distance.mean(),
        avg_total=trips.total_amt.mean(),
        min_pickup=trips.trip_pickup_date_time.min(),
        max_pickup=trips.trip_pickup_date_time.max(),
    ).execute()

    row = summary.iloc[0]
    mo.md(
        f"""
        ## Snapshot

        - **Total trips:** {int(row['total_trips']):,}
        - **Date range:** {row['min_pickup']} → {row['max_pickup']}
        - **Avg fare:** ${row['avg_fare']:.2f}
        - **Avg total amount:** ${row['avg_total']:.2f}
        - **Avg distance:** {row['avg_distance']:.2f} miles
        """
    )
    return


@app.cell
def _(mo, px, trips):
    trips_with_day = trips.mutate(day=trips.trip_pickup_date_time.date())
    daily_expr = (
        trips_with_day
        .group_by("day")
        .aggregate(trips=trips_with_day.count(), avg_fare=trips_with_day.fare_amt.mean())
        .order_by("day")
    )
    daily_df = daily_expr.execute()

    fig_daily = px.line(
        daily_df,
        x="day",
        y="trips",
        title="Daily Trip Volume",
        markers=True,
    )
    fig_daily.update_layout(xaxis_title="Pickup day", yaxis_title="Trips")

    mo.md("## 1) Trip volume over time")
    fig_daily
    return (daily_df,)


@app.cell
def _(ibis, mo, px, trips):
    payment_df = (
        trips.group_by("payment_type")
        .aggregate(trips=trips.count())
        .order_by(ibis.desc("trips"))
        .execute()
    )

    fig_payment = px.bar(
        payment_df,
        x="payment_type",
        y="trips",
        title="Trips by Payment Type",
        text="trips",
    )
    fig_payment.update_layout(xaxis_title="Payment type", yaxis_title="Trips")

    mo.md("## 2) Payment behavior")
    fig_payment
    return (payment_df,)


@app.cell
def _(mo, px, trips):
    fare_df = trips.select("fare_amt", "trip_distance", "tip_amt", "total_amt").execute()

    fig_fare = px.histogram(
        fare_df,
        x="fare_amt",
        nbins=60,
        title="Fare Amount Distribution",
    )
    fig_fare.update_layout(xaxis_title="Fare amount ($)", yaxis_title="Trips")

    mo.md("## 3) Fare distribution")
    fig_fare
    return


@app.cell
def _(daily_df, mo, payment_df):
    busiest_day = daily_df.sort_values("trips", ascending=False).iloc[0]
    top_payment = payment_df.sort_values("trips", ascending=False).iloc[0]

    mo.md(
        f"""
        ## Key findings

        - **Busiest day:** {busiest_day['day']} with **{int(busiest_day['trips']):,}** trips.
        - **Top payment type:** **{top_payment['payment_type']}** with **{int(top_payment['trips']):,}** trips.
        - Fare distribution is right-skewed, with most trips clustered at lower fare values.
        """
    )
    return


if __name__ == "__main__":
    app.run()
