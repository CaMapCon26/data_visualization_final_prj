from vietjobs_analysis.it_filtering import classify_title


def test_clear_technical_non_it_and_ambiguous_titles():
    assert classify_title("Senior Backend Developer").decision == "include"
    assert classify_title("Nhân Viên Kinh Doanh Phần Mềm").decision == "exclude"
    assert classify_title("Business Analyst").decision == "review"
    assert classify_title("Thiết kế đồ họa").decision == "exclude"

