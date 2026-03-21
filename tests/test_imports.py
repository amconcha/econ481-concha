"""Smoke tests to verify all modules can be imported."""

def test_import_tables():
    """Test that tables module can be imported."""
    from auxiliary import tables
    assert hasattr(tables, "format_table4")
    assert hasattr(tables, "format_table5_partial")
    assert hasattr(tables, "create_table5_partial")
    assert hasattr(tables, "format_table6")
    assert hasattr(tables, "create_table6")
    assert hasattr(tables, "create_table8")
    assert hasattr(tables, "create_table9")
    assert hasattr(tables, "create_table10")
    assert hasattr(tables, "format_robustness_licensing")
    assert hasattr(tables, "create_robustness_licensing")
    assert hasattr(tables, "format_robustness_weights")
    assert hasattr(tables, "create_robustness_weights")
    assert hasattr(tables, "create_extension_age_groups")

def test_import_plots():
    """Test that plots module can be imported."""
    from auxiliary import plots
    assert hasattr(plots, "plot_figure4")
    assert hasattr(plots, "plot_figure6")
    assert hasattr(plots, "plot_figure7")
    assert hasattr(plots, "plot_figure9")
    assert hasattr(plots, "plot_figure10")
    assert hasattr(plots, "plot_figure6_extension")