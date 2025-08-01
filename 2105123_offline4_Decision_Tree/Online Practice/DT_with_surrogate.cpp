#include<iostream>
#include<string>
#include<vector>
#include<unordered_map>
#include<unordered_set>
#include<cmath>
#include<algorithm>
#include<fstream>
#include<sstream>
#include<limits>
using namespace std;
#define PRINT 0
#define MUST 0

bool my_func_validity_check_double(const string& str) {
    if (str.empty()) return false;
    
    bool has_dot = false;
    bool has_digit = false;
    
    for (size_t i = 0; i < str.length(); i++) {
        char c = str[i];
        
        if (i == 0 && (c == '+' || c == '-')) continue;
        
        if (c == '.') {
            if (has_dot) return false;
            has_dot = true;
            continue;
        }
        
        if (isdigit(c)) {
            has_digit = true;
            continue;
        }
        
        return false;
    }
    
    return has_digit;
}

class ATTRIBUTE{
    string name;
    vector<string> value_list;
    unordered_set<string> value_set; 
    bool is_numeric;
    vector<double> numerical_ranges_for_attribute; 
    
    public:
    ATTRIBUTE(){}
    ATTRIBUTE(string name, const vector<string>& value_list,bool is_numeric=false) 
    {
        this->name = name;
        this->value_list = value_list;
        for(const string& val : value_list) {
            value_set.insert(val);
        }
        this->is_numeric = is_numeric;
    }
    
    void set_name(string name) 
    { 
        this->name = name; 
    }
    string get_name() const 
    { 
        return this->name; 
    }
    void set_value_list(const vector<string>& value_list) 
    {
        this->value_list = value_list;
        value_set.clear();
        for(const string& val : value_list) 
        {
            value_set.insert(val);
        }
    }
    vector<string> get_value_list() const 
    { 
        return this->value_list; 
    }
    bool has_value(const string& val) const 
    { 
        if(val.empty()) 
         return false;
        if(value_set.count(val) > 0)
         return true; 
        return false;
    }
    void set_is_numeric(bool is_numeric) 
    { 
        this->is_numeric = is_numeric; 
    }
    bool get_is_numeric() const 
    { 
        return is_numeric; 
    }
    void set_numerical_ranges_for_attribute(const vector<double>& range_list) 
    {
        this->numerical_ranges_for_attribute = range_list;
    }
    vector<double> get_numerical_ranges_for_attribute() const 
    {
        return numerical_ranges_for_attribute;
    }
    string convert_numeric_attrinute_to_ranges(double value) const 
    {
        if (!is_numeric || numerical_ranges_for_attribute.empty()) {
            return to_string(value);
        }
        
        for (size_t i = 0; i < numerical_ranges_for_attribute.size(); i++) {
            if (value <= numerical_ranges_for_attribute[i]) {
                if (i == 0) {
                    return "<= " + to_string(numerical_ranges_for_attribute[i]);
                } else {
                    return "(" + to_string(numerical_ranges_for_attribute[i-1]) + ", " + to_string(numerical_ranges_for_attribute[i]) + "]";
                }
            }
        }
        return ("> " + to_string(numerical_ranges_for_attribute.back()));
    }
    
    void print() const
    {
        cout << "Attribute Name: " << name << endl;
        cout << "Type: " << (is_numeric ? "Numeric" : "Categorical") << endl;
        cout << "Possible Values: ";
        for(const string& val : value_list) {
            cout << val << " ";
        }
        cout << endl;
        if (is_numeric && !numerical_ranges_for_attribute.empty()) 
        {
            cout << "Numeric range_list: ";
            for (double threshold : numerical_ranges_for_attribute) {
                cout << threshold << " ";
            }
            cout << endl;
        }
    }
};

class ATTRIBUTE_NODE 
{
public:
    ~ATTRIBUTE_NODE(){}
    virtual bool is_this_leaf_node() const = 0;
    virtual int get_depth() const = 0;
    virtual void print_node_info() const = 0;
};

class LEAF_ATTRIBUTE_NODE : public ATTRIBUTE_NODE 
{
    int depth;
    string label_name;
    
public:
    LEAF_ATTRIBUTE_NODE(const string& label_name, int depth) 
    {
        this->label_name = label_name;
        this->depth = depth;
    }
    
    bool is_this_leaf_node() const 
    { 
        return true; 
    }
    int get_depth() const 
    { 
        return depth; 
    }
    string get_label() const 
    { 
        return label_name; 
    }
    void print_node_info() const 
    {
        cout << "Leaf Node: " << label_name << ", Depth: " << depth << endl;
    }
};
class INTERMEDIATE_ATTRIBUTE_NODE : public ATTRIBUTE_NODE 
{
    ATTRIBUTE attribute;
    unordered_map<string, ATTRIBUTE_NODE*> all_children; 
    int depth;
    string default_label; 
    // Add these new member variables:
    vector<pair<ATTRIBUTE, double>> surrogate_chain; // (attribute, agreement_score)
    static const int MAX_SURROGATES = 3; // Maximum number of surrogates to store


public:
    // Add these new methods:
    void set_surrogate_chain(const vector<pair<ATTRIBUTE, double>>& surrogates) {
        surrogate_chain = surrogates;
    }
    vector<pair<ATTRIBUTE, double>> get_surrogate_chain() const {
        return surrogate_chain;
    }    
    
    INTERMEDIATE_ATTRIBUTE_NODE(const ATTRIBUTE& attribute, int depth, const string& default_label = "")
    {
        this->attribute = attribute;
        this->depth = depth;
        this->default_label = default_label;
    }
    
    ~INTERMEDIATE_ATTRIBUTE_NODE() 
    {
        for(auto& child : all_children) 
        {
            delete child.second;
        }
    }
    
    bool is_this_leaf_node() const 
    { 
        return false; 
    }
    ATTRIBUTE get_attribute() const 
    { 
        return this->attribute; 
    }
    int get_depth() const 
    { 
        return depth; 
    }
    void add_child(const string& value, ATTRIBUTE_NODE* child_node) 
    {
        all_children[value] = child_node;
    }
    ATTRIBUTE_NODE* get_child(const string& value) const {
        auto it = all_children.find(value);
        return (it != all_children.end()) ? it->second : nullptr;
    }
    string get_default_label() const 
    { 
        return default_label; 
    }
    unordered_map<string, ATTRIBUTE_NODE*>& get_all_children() 
    { 
        return all_children; 
    }
    void print_node_info() const  {
        cout << "Intermediate Node: " << attribute.get_name() << ", Depth: " << depth << endl;
        cout << "Children: ";
        for(const auto& child : all_children) {
            cout << child.first << " ";
        }
        cout << endl;
    }
};
class DECISION_TREE_HELPER {
    ATTRIBUTE_NODE* root_node;
    vector<unordered_map<string,string>>training_data;
    
public:
    DECISION_TREE_HELPER(ATTRIBUTE_NODE* root_node)
    {
        this->root_node = root_node;
    }
    
    ~DECISION_TREE_HELPER() 
    {
        delete root_node;
    }
    void set_training_data(const vector<unordered_map<string,string>>&training_data)
    {
        this->training_data=training_data;
    }
string map_surrogate_to_primary(const vector<unordered_map<string,string>>&training_data,const string& surrogate_value, 
                               const ATTRIBUTE& surrogate_attr, 
                               const ATTRIBUTE& primary_attr) const {
    
    // Find which primary split value this surrogate value should map to
    // by looking at training data patterns
    
    unordered_map<string, unordered_map<string, int>> mapping_counts;
    
    // Count co-occurrences in training data
    for(const auto& instance : training_data) {
        auto primary_it = instance.find(primary_attr.get_name());
        auto surrogate_it = instance.find(surrogate_attr.get_name());
        
        if(primary_it != instance.end() && surrogate_it != instance.end() 
           && !primary_it->second.empty() && !surrogate_it->second.empty()) {
            
            string primary_val = primary_it->second;
            string surr_val = surrogate_it->second;
            
            // Handle numeric attributes
            if(primary_attr.get_is_numeric() && my_func_validity_check_double(primary_val)) {
                double num_val = stod(primary_val);
                primary_val = primary_attr.convert_numeric_attrinute_to_ranges(num_val);
            }
            
            if(surrogate_attr.get_is_numeric() && my_func_validity_check_double(surr_val)) {
                double num_val = stod(surr_val);
                surr_val = surrogate_attr.convert_numeric_attrinute_to_ranges(num_val);
            }
            
            mapping_counts[surr_val][primary_val]++;
        }
    }
    
    // Find the most common primary value for this surrogate value
    if(mapping_counts.find(surrogate_value) != mapping_counts.end()) {
        string best_primary_value;
        int max_count = 0;
        
        for(const auto& pair : mapping_counts[surrogate_value]) {
            if(pair.second > max_count) {
                max_count = pair.second;
                best_primary_value = pair.first;
            }
        }
        
        return best_primary_value;
    }
    
    // Fallback: return first available primary value
    vector<string> primary_values = primary_attr.get_value_list();
    return primary_values.empty() ? "" : primary_values[0];
}    
    
    string predict_helper(const unordered_map<string,string>& instance) const 
    {
        ATTRIBUTE_NODE* node = root_node;
        if (!node) 
            return "";
        
        while(!node->is_this_leaf_node()) 
        {
            const INTERMEDIATE_ATTRIBUTE_NODE* internal_node = static_cast<const INTERMEDIATE_ATTRIBUTE_NODE*>(node);
            string attr_name = internal_node->get_attribute().get_name();
            auto it = instance.find(attr_name);
            /*if (it == instance.end()) 
            {
                return internal_node->get_default_label();
            }*/
        if (it == instance.end() || it->second.empty()) {
            // Try surrogates
            auto surrogates = internal_node->get_surrogate_chain();
            for(const auto& surrogate_pair : surrogates) {
                const ATTRIBUTE& surrogate_attr = surrogate_pair.first;
                auto surrogate_it = instance.find(surrogate_attr.get_name());
                if(surrogate_it != instance.end() && !surrogate_it->second.empty()) {
                    // Use surrogate attribute for split decision
                    string surrogate_value = surrogate_it->second;
                    if(surrogate_attr.get_is_numeric() && my_func_validity_check_double(surrogate_value)) {
                        double numeric_val = stod(surrogate_value);
                        surrogate_value = surrogate_attr.convert_numeric_attrinute_to_ranges(numeric_val);
                    }
                    ATTRIBUTE_NODE* child = internal_node->get_child(map_surrogate_to_primary(training_data,surrogate_value, surrogate_attr, internal_node->get_attribute()));
                    if(child) {
                        node = child;
                        break; // Found valid surrogate
                    }
                }
            }
            // If no surrogate worked, use default
            if(node == internal_node) {
                return internal_node->get_default_label();
            }
            continue; // Skip the normal processing since we used surrogate
        }           
            string lookup_value = it->second;
            if (internal_node->get_attribute().get_is_numeric()) 
            {
                if(my_func_validity_check_double(it->second))
                {
                    double numeric_val = stod(it->second);
                    lookup_value = internal_node->get_attribute().convert_numeric_attrinute_to_ranges(numeric_val);
               } 
                else
                {
                   return internal_node->get_default_label();
                }
            }
            
            ATTRIBUTE_NODE* child = internal_node->get_child(lookup_value);
            if (!child) {
                return internal_node->get_default_label();
            }
            
            node = child;
        }
        
        return (static_cast<const LEAF_ATTRIBUTE_NODE*>(node)->get_label());
    }
    void print_helper(ATTRIBUTE_NODE* root, int spaces) const 
    {
        if (!root) 
        {
            cout << "Tree is empty...." << endl;
            return;
        }
        
        for(int i = 0; i < spaces; i++) cout << " ";
        root->print_node_info();
        
        if (!root->is_this_leaf_node()) 
        {
            INTERMEDIATE_ATTRIBUTE_NODE* internal_node = static_cast<INTERMEDIATE_ATTRIBUTE_NODE*>(root);
            for(const auto& child : internal_node->get_all_children()) 
            {
                for(int i = 0; i < spaces; i++) cout << " ";
                cout << "Value: " << child.first << " -> " << endl;
                print_helper(child.second, spaces + 4);
            }
        }
    }
    void print_tree() const 
    {
        if (!root_node) 
        {
            cout << "Tree is empty...." << endl;
            return;
        }
        print_helper(root_node, 0);
    }
    ATTRIBUTE_NODE* get_root() const 
    { 
        return root_node; 
    }
};

class DECISION_TREE 
{
    enum Criteria 
    { 
        IG, 
        IGR, 
        NWIG 
    };
    vector<unordered_map<string, string>> training_data; 
    vector<ATTRIBUTE> attributes;
    ATTRIBUTE y_attribute;
    vector<ATTRIBUTE> x_attributes;
    DECISION_TREE_HELPER* tree;
    Criteria criteria;
    int max_depth;
    
public:
    DECISION_TREE()
    {
        this->max_depth = 0;
        this->criteria = IG;
        this->tree = nullptr;
    } 
    ~DECISION_TREE() 
    {
        delete tree;
    }
    
    void print_tree() const 
    {
        cout << "Attributes:" << endl;
        for(const auto& attr : attributes) {
            attr.print();
        }
        cout << "................................................." << endl;
        if(tree) tree->print_tree();
    } 
    
    void replacing_null_values() 
    {
        unordered_map<string, string> most_common_value;
        unordered_map<string, unordered_map<string, int>> attribute_value_count;
        
        for(const auto& cur_instance : training_data) 
        {
            for(const auto& attr : cur_instance) 
            {
                if(!attr.second.empty()) 
                {
                    attribute_value_count[attr.first][attr.second]++;
                }
            }
        }
        
        for(const auto& attr : attribute_value_count) 
        {
            int max_count = 0;
            string most_common;
            for(const auto& val_count : attr.second) 
            {
                if(val_count.second > max_count) 
                {
                    max_count = val_count.second;
                    most_common = val_count.first;
                }
            }
            most_common_value[attr.first] = most_common;
        }
        
        for(auto& instance : training_data) 
        {
            for(auto& attr : instance) 
            {
                if(attr.second.empty() || attr.second == "null" || attr.second == "NULL" || attr.second=="?") 
                {
                    attr.second = most_common_value[attr.first];
                }
            }
        }
    }
    void dividing_numeric_attributes_discritization(ATTRIBUTE& attr) {
        if (!attr.get_is_numeric()) 
        return;
        
        vector<double> numeric_values;
        unordered_set<string> unique_values;
        for(const auto& instance : training_data) 
        {   auto it = instance.find(attr.get_name());
            if(it != instance.end() && !it->second.empty()) 
            {
                    double val = stod(it->second);
                    numeric_values.push_back(val);
                    unique_values.insert(it->second);
            }
        }
        
        if (numeric_values.empty()) 
             return;
        sort(numeric_values.begin(), numeric_values.end());
         
        int num_bins = min(5, (int)unique_values.size());
        if (num_bins <= 1) return;
        
        vector<double> range_list;
        for (int i = 1; i < num_bins; i++) {
            int idx = (numeric_values.size() * i) / num_bins;
            if (idx < numeric_values.size()) {
                range_list.push_back(numeric_values[idx]);
            }
        }
        sort(range_list.begin(), range_list.end());
        range_list.erase(unique(range_list.begin(), range_list.end()), range_list.end());
        
        attr.set_numerical_ranges_for_attribute(range_list);
        vector<string> range_values;
        if (!range_list.empty()) {
            range_values.push_back("<= " + to_string(range_list[0]));
            for (size_t i = 1; i < range_list.size(); i++) {
                range_values.push_back("(" + to_string(range_list[i-1]) + ", " + to_string(range_list[i]) + "]");
            }
            range_values.push_back("> " + to_string(range_list.back()));
        }
        
        attr.set_value_list(range_values);
    }
    
    unordered_map<string, vector<int>> get_split_indices(const vector<int>& data_indices, const ATTRIBUTE& attribute) const 
    {
       // string filename = "split_indices.txt";
       // ofstream outfile;
       // outfile.open(filename,ios::app);
        
        unordered_map<string, vector<int>> split_indices;
        //outfile<<attribute.get_name()<<endl;
        
        for(int idx : data_indices) 
        {
            const auto& instance = training_data[idx];
            auto it = instance.find(attribute.get_name());
            if(it != instance.end()) 
            {
                string value = it->second;
                if (attribute.get_is_numeric()) 
                {
                        double numeric_val = stod(it->second);
                        value = attribute.convert_numeric_attrinute_to_ranges(numeric_val);
                }
                
                split_indices[value].push_back(idx);
            }
        }
        
        for(const string& val : attribute.get_value_list()) 
        {
            if(split_indices.find(val) == split_indices.end()) 
            {
                split_indices[val] = vector<int>();
            }
        }
        // for(const auto& pair : split_indices) {
        //     outfile << "Value: " << pair.first << " -> Indices: ";
        //     for(int idx : pair.second) {
        //         outfile << idx << " ";
        //     }
        //     outfile << endl;
        // }
        
        return split_indices;
    }

    double get_entropy(const vector<int>& data_indices) const 
    {
        if(data_indices.empty()) return 0.0;
        
        unordered_map<string, int> value_count;
        for(int idx : data_indices) 
        {
            const auto& instance = training_data[idx];
            auto it = instance.find(y_attribute.get_name());
            if(it != instance.end()) 
            {
                value_count[it->second]++;
            }
        }
        double entropy = 0.0;
        int total = data_indices.size();
        for(const auto& val : value_count) 
        {
            double p =(double)(val.second) / total;
            if(p > 0) 
            {
                entropy -= p * log2(p);
            }
        } 
        return entropy;
    }

    double information_gain(const vector<int>& data_indices, const ATTRIBUTE& attribute) const 
    {
        if(data_indices.empty()) 
            return 0.0;
        
        double parent_entropy = get_entropy(data_indices);
        double weighted_entropy = 0.0;
        auto split_indices = get_split_indices(data_indices, attribute);
        for(const auto& split : split_indices) 
        {
            if(!split.second.empty()) 
            {
                double weight = (double)(split.second.size()) / data_indices.size();
                double subset_entropy = get_entropy(split.second);
                weighted_entropy += weight * subset_entropy;
            }
        }
        
        return (parent_entropy - weighted_entropy);
    }
    
    double information_gain_ratio(const vector<int>& data_indices, const ATTRIBUTE& attribute) const 
    {
        double inf_gain = information_gain(data_indices, attribute);
        double split_inf = 0.0;
        
        auto split_indices = get_split_indices(data_indices, attribute);
        
        for(const auto& split : split_indices) 
        {
            if(!split.second.empty()) 
            {
                double p = (double)(split.second.size()) / data_indices.size();
                split_inf -= p * log2(p);
            }
        }
        
        return ((split_inf == 0.0) ? 0.0 : (inf_gain / split_inf));
    }
    
    double normalized_weighted_information_gain(const vector<int>& data_indices, const ATTRIBUTE& attribute) const 
    {
        double inf_gain = information_gain(data_indices, attribute);
        int k = attribute.get_value_list().size();
        int dataset_size = data_indices.size();
        
        if(dataset_size == 0) return 0.0;
        
        double normalization_factor = log2(k + 1);
        double penalty_factor = max(0.0, 1.0 - (double)(k - 1) / dataset_size);
        
        return ((normalization_factor == 0.0) ? 0.0 : ((inf_gain / normalization_factor) * penalty_factor));
    }
    
    double choose_criteria(const vector<int>& data_indices, const ATTRIBUTE& attribute) const 
    {
        switch(criteria) {
            case IG:
                return information_gain(data_indices, attribute);
            case IGR:
                return information_gain_ratio(data_indices, attribute);
            case NWIG:
                return normalized_weighted_information_gain(data_indices, attribute);
            default:
                return information_gain(data_indices, attribute);
        }
    }
    
    void set_criteria(const string& criteria_name) 
    {
        if(criteria_name == "IG") {
            criteria = IG;
        } else if(criteria_name == "IGR") {
            criteria = IGR;
        } else if(criteria_name == "NWIG") {
            criteria = NWIG;
        } else {
            criteria = IG;
        }
        if(PRINT)
        {
        cout << "Criteria set to " << criteria_name << endl;
        }

    }
    void set_max_depth(int max_depth) {
        this->max_depth = max_depth;
        if(PRINT)
        {
        cout << "Max depth set to " << max_depth << endl;
        }

    }
    string get_most_common_value(const vector<int>& data_indices, const string& attr_name) const 
    {
        unordered_map<string, int> value_count;
        
        for(int idx : data_indices) {
            const auto& instance = training_data[idx];
            auto it = instance.find(attr_name);
            if(it != instance.end()) {
                value_count[it->second]++;
            }
        }
        
        string most_common_value;
        int max_count = 0;
        for(const auto& v : value_count) 
        {
            if(v.second > max_count) 
            {
                max_count = v.second;
                most_common_value = v.first;
            }
        }
        
        return most_common_value;
    }

    ATTRIBUTE_NODE* build_tree(const vector<ATTRIBUTE>& attributes, const vector<int>& current_indices, const vector<int>& parent_indices, int current_depth) 
    {
        if(current_indices.empty()) 
        {
            string y_attr_name = y_attribute.get_name();
            return new LEAF_ATTRIBUTE_NODE(get_most_common_value(parent_indices, y_attr_name), current_depth);
        }
        
        if(attributes.empty() || (max_depth > 0 && current_depth >= max_depth)|| (current_depth>=50)) 
        {
            string y_attr_name = y_attribute.get_name();
            return new LEAF_ATTRIBUTE_NODE(get_most_common_value(current_indices, y_attr_name), current_depth);
        }
        
        string first_label;
        bool same_label = true;
        bool first = true;
        
        for(int idx : current_indices) 
        {
            const auto& instance = training_data[idx];
            auto it = instance.find(y_attribute.get_name());
            if(it != instance.end()) 
            {
                if(first) 
                {
                    first_label = it->second;
                    first = false;
                }
                 
                else if(it->second != first_label) {
                    same_label = false;
                    break;
                }
            }
        }
        
        if(same_label) 
        {
         return new LEAF_ATTRIBUTE_NODE(first_label, current_depth);
        }
        
        double max_score = -1.0;
        ATTRIBUTE max_score_attribute;
        bool found_valid_attribute = false;
        for(const auto& attr : attributes) {
            double score = choose_criteria(current_indices, attr);
            if(!found_valid_attribute || score > max_score) 
            {
                max_score = score;
                max_score_attribute = attr;
                found_valid_attribute = true;
            }
        }
        
        if(!found_valid_attribute || max_score <= 0.0) {
            string y_attr_name = y_attribute.get_name();
            return new LEAF_ATTRIBUTE_NODE(get_most_common_value(current_indices, y_attr_name), current_depth);
        }
        
        string y_attr_name = y_attribute.get_name();
        string default_label = get_most_common_value(current_indices, y_attr_name);
        INTERMEDIATE_ATTRIBUTE_NODE* node = new INTERMEDIATE_ATTRIBUTE_NODE(
            max_score_attribute, current_depth, default_label);
        vector<pair<ATTRIBUTE, double>> surrogates = find_surrogates(current_indices, max_score_attribute, attributes);
        node->set_surrogate_chain(surrogates);    
        
        auto split_indices = get_split_indices(current_indices, max_score_attribute);
        
        vector<ATTRIBUTE> new_attr_list;
        for(const auto& attr : attributes) {
            if(attr.get_name() != max_score_attribute.get_name()) {
                new_attr_list.push_back(attr);
            }
        }
        for(const auto& split : split_indices) {
            node->add_child(split.first, build_tree(new_attr_list, split.second, current_indices, current_depth + 1));
        }
        
        return node;
    }
    
    bool set_attribute(const vector<unordered_map<string,string>>& data, const string& y_attribute_name) 
    {        
        unordered_set<string> attribute_set;
        for(const auto& instance : data) {
            for(const auto& pair : instance) {
                attribute_set.insert(pair.first);
            }
        }
        //cout << "Attributes found in the dataset: " << attribute_set.size() << endl;
        if(attribute_set.find(y_attribute_name) == attribute_set.end()) 
        {
          //  cout << "Y attribute not found in the dataset." << endl;
            return false;
        }
        
        vector<ATTRIBUTE> attributes;
        for(const string& attr : attribute_set) 
        {
            unordered_set<string> value_set;
            bool all_numeric = true;
            
            for(const auto& instance : data) 
            {
                auto it = instance.find(attr);
                if(it != instance.end()) {
                    value_set.insert(it->second);
                    if (attr != y_attribute_name && !it->second.empty()) {
                        if(my_func_validity_check_double(it->second))
                        {
                            stod(it->second);
                        } 
                        else
                        {
                            all_numeric = false;
                        }
                    }
                }
            }
            
            vector<string> values(value_set.begin(), value_set.end());
            bool is_numeric = (attr != y_attribute_name) && all_numeric && (value_set.size() > 5);
            attributes.push_back(ATTRIBUTE(attr, values, is_numeric));
        }
        
        this->attributes = attributes;
        bool found = false;
        for(const auto& attr : this->attributes) {
            if(attr.get_name() == y_attribute_name) {
                y_attribute = attr;
                found = true;
                break;
            }
        }
        if(!found) {
            vector<string> empty_values;
            y_attribute = ATTRIBUTE("null", empty_values);
            return false;
        }
        x_attributes.clear();
        for(auto& attr : this->attributes) {
            if(attr.get_name() != y_attribute_name && attr.get_name() != "Id") {
                if(attr.get_is_numeric()) {
                    dividing_numeric_attributes_discritization(attr);
                }
                x_attributes.push_back(attr);
            }
        }
        
        return true;
    }
    
    bool fit(const string& y_attribute, const vector<unordered_map<string,string>>& training_data) {
        if(training_data.empty()) {
            //cout << "Training data is empty!" << endl;
            return false;
        }
        
        if(training_data[0].find(y_attribute) == training_data[0].end()) {
           // cout << "Y attribute '" << y_attribute << "' not found in training data!" << endl;
            return false;
        }
        
       // cout << "Fitting the decision tree with y_attribute: " << y_attribute << endl;
        this->training_data = training_data;
        //cout << "Training data size: " << this->training_data.size() << endl;
        
        if(!set_attribute(training_data, y_attribute)) {
           // cout << "Failed to set attributes!" << endl;
            return false;
        }
        
        if(this->y_attribute.get_name() == "null") {
           // cout << "Y attribute not found in the training data." << endl;
            return false;
        }
        
       // cout << "Y attribute found: " << this->y_attribute.get_name() << endl;
        //cout << "X attributes found: " << x_attributes.size() << endl;
        
        //replacing_null_values();
       // cout << "Building decision tree..." << endl;
        vector<int> all_indices;
        all_indices.reserve(this->training_data.size());
        for(int i = 0; i < this->training_data.size(); i++) {
            all_indices.push_back(i);
        }
        ATTRIBUTE_NODE* root = build_tree(x_attributes, all_indices, all_indices, 0);
        tree = new DECISION_TREE_HELPER(root);
        tree->set_training_data(training_data);
        
        
       // cout << "Decision tree built successfully!" << endl;
        return true;
    }
    
    string predict(const unordered_map<string,string>& cur_instance) const
    {
        return tree->predict_helper(cur_instance);
    }
    double evaluate_correct_prediction(const vector<unordered_map<string,string>>& test_data) const 
    {
        if(test_data.empty()) 
        {
            cout << "Test data is empty!" << endl;
            return 0.0;
        }
        
        if(y_attribute.get_name() == "null") 
        {
            if(PRINT)
            {
            cout << "Y attribute not set...................... Cannot evaluate." << endl;
            }

            return 0.0;
        }
        
        int correct = 0;
        int total_valid = 0;
        
        for(const auto& instance : test_data) 
        {
            auto it = instance.find(y_attribute.get_name());
            if(it == instance.end()) 
            {
                continue;
            }
            
            string predicted = predict(instance);
            string actual = it->second;
            if(PRINT || MUST)
            {
                cout<<"Predicted : "<<predicted <<"  --------------- "<<"Actual value : "<<actual<<endl;
            }
            if(!predicted.empty() && predicted == actual) {
                correct++;
            }
            total_valid++;
        }
        
        return ((total_valid == 0) ? 0.0 : (double)(correct) / total_valid);
    }
    
    int count_nodes(ATTRIBUTE_NODE* node) const {
        if(!node) return 0;
        
        if(node->is_this_leaf_node()) {
            return 1;
        }
        
        INTERMEDIATE_ATTRIBUTE_NODE* internal = 
            static_cast<INTERMEDIATE_ATTRIBUTE_NODE*>(node);
        int total = 1;
        
        for(const auto& child : internal->get_all_children()) 
        {
            total += count_nodes(child.second);
        }
        
        return total;
    }
    
    int get_tree_depth(ATTRIBUTE_NODE* node) const 
    {
        if(!node) return 0;
        
        if(node->is_this_leaf_node()) 
        {
            return 0;
        }
        
        INTERMEDIATE_ATTRIBUTE_NODE* internal = 
            static_cast<INTERMEDIATE_ATTRIBUTE_NODE*>(node);
        int max_depth = 0;
        
        for(const auto& child : internal->get_all_children()) 
        {
            max_depth = max(max_depth, get_tree_depth(child.second));
        }
        
        return max_depth + 1;
    }
    int get_node_count() const 
    {
        if(!tree || !tree->get_root()) return 0;
        return count_nodes(tree->get_root());
    }
    int get_actual_depth() const 
    {
        if(!tree || !tree->get_root()) return 0;
        return get_tree_depth(tree->get_root());
    }
    
   
double calculate_agreement(const vector<int>& data_indices, 
                          const ATTRIBUTE& primary_attr, 
                          const ATTRIBUTE& surrogate_attr) const {
    auto primary_splits = get_split_indices(data_indices, primary_attr);
    auto surrogate_splits = get_split_indices(data_indices, surrogate_attr);
    
    int total_agreements = 0;
    int total_instances = 0;
    
    // Count agreements between primary and surrogate splits
    for(int idx : data_indices) {
        string primary_value = primary_attr.get_value_list()[idx];
        string surrogate_value = surrogate_attr.get_value_list()[idx];
        
        // Check if both splits assign to same majority class
        if((primary_splits[primary_value]== surrogate_splits[surrogate_value])) {
            total_agreements++;
        }
        total_instances++;
    }
    
    return (total_instances > 0) ? (double)total_agreements / total_instances : 0.0;
}

vector<pair<ATTRIBUTE, double>> find_surrogates(const vector<int>& data_indices, 
                                               const ATTRIBUTE& primary_attr, 
                                               const vector<ATTRIBUTE>& available_attrs) const {
    vector<pair<ATTRIBUTE, double>> surrogates;
    
    for(const auto& attr : available_attrs) {
        if(attr.get_name() != primary_attr.get_name()) {
            double agreement = calculate_agreement(data_indices, primary_attr, attr);
            surrogates.push_back({attr, agreement});
        }
    }
    
    // Sort by agreement score (descending)
    sort(surrogates.begin(), surrogates.end(), 
         [](const auto& a, const auto& b) { return a.second > b.second; });
    
    // Keep only top surrogates
    int MAX_SURROGATES=3;
    if(surrogates.size() > MAX_SURROGATES) {
        surrogates.resize(MAX_SURROGATES);
    }
    
    return surrogates;
}    
};