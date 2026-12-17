// 验证 fcitx5 CommonCandidateList::candidate(idx) 的索引语义
#include <fcitx/candidatelist.h>
#include <fcitx/text.h>
#include <iostream>
#include <memory>
#include <string>

using namespace fcitx;

class TestCand : public CandidateWord {
public:
    TestCand(std::string s) : CandidateWord(Text(s)), s_(std::move(s)) {}
    void select(InputContext *) const override {}
private:
    std::string s_;
};

int main() {
    CommonCandidateList cl;
    cl.setPageSize(5);
    for (int i = 0; i < 10; ++i) {
        cl.append(std::make_unique<TestCand>("C" + std::to_string(i)));
    }
    std::cout << "total size()=" << cl.size() << " totalPages()=" << cl.totalPages() << "\n";
    cl.setPage(0);
    std::cout << "[page0] currentPage=" << cl.currentPage() << " size()=" << cl.size()
              << " candidate(0)=" << cl.candidate(0).text().toString() << "\n";
    cl.setPage(1);
    std::cout << "[page1] currentPage=" << cl.currentPage() << " size()=" << cl.size() << "\n";
    std::cout << "  NEW candidate(idx=0)     -> " << cl.candidate(0).text().toString()
              << "  (expect C5 = page2 first)\n";
    try {
        std::cout << "  OLD candidate(global=5)  -> " << cl.candidate(5).text().toString() << "\n";
    } catch (const std::exception &e) {
        std::cout << "  OLD candidate(global=5)  -> THROW: " << e.what() << "\n";
    }
    return 0;
}
